# source:
# https://perfiliev.com/blog/how-to-calculate-gamma-exposure-and-zero-gamma-level
# https://www.reddit.com/r/algotrading/comments/1niqfdr/sharing_gamma_exposure_calculator_useful_for_0dte

from AlgorithmImports import *
import json
from collections import defaultdict

class GammaExposureAlgorithm(QCAlgorithm):
    
    def initialize(self):
        self.set_start_date(2026, 1, 1)
        self.set_end_date(2026, 12, 31)
        self.set_cash(100000)
        self.universe_settings.resolution = Resolution.MINUTE
        
        self._spx = self.add_index("SPX")
        self._spxw = self.add_index_option(self._spx.symbol, "SPXW")
        self._spxw.set_filter(lambda x: x.weeklys_only().strikes(-200, 200).expiration(0, 0))
        
        self.schedule.On(self.date_rules.every_day(), self.time_rules.after_market_open, self.calculate_gex)
        self.schedule.On(self.date_rules.every_day(), self.time_rules.after_market_close, self.store_close_price)
        self.object_open_store_key = f"gex_open_{self.time.strftime('%Y%m%d')}"
        self.object_close_store_key = f"gex_close_{self.time.strftime('%Y%m%d')}"
        
    def OnData(self, data):
        pass
    
    def store_close_price(self):
        spot = self._spx.price
        if spot == 0:
            self.log("ERROR: No SPX price")
            return
        export_data = {
            'timestamp': self.time.isoformat(),
            'price': float(spot),
        }
        try:
            success = self.object_store.save(self.object_close_store_key, json.dumps(export_data))
            self.log(f"{'✓' if success else '✗'} Export: {len(strikes)} strikes")
        except Exception as e:
            self.log(f"Export error: {e}")


    def calculate_gex(self):
        spot = self._spx.price
        if spot == 0:
            self.log("ERROR: No SPX price")
            return
            
        chains = self.current_slice.option_chains.get(self._spxw.symbol, None)
        if not chains: return
                
        gex_data = defaultdict(lambda: {'call_gex': 0, 'put_gex': 0, 'total_gex': 0})
        total_gex = contracts = 0
        today = self.time.date()
        
        for c in chains:

            if c.expiry.date() != today or not c.greeks or c.greeks.gamma == 0:
                continue

            strike = float(c.strike)
            gamma = c.greeks.gamma
            #oi = getattr(c, 'OpenInterest', None) or c.Volume or 1000
            oi = c.open_interest
            
            contract_gex = gamma * oi * 100 * (spot ** 2)
            adjusted_gex = -contract_gex if c.right == OptionRight.CALL else contract_gex
            
            if c.right == OptionRight.CALL:
                gex_data[strike]['call_gex'] += adjusted_gex
            else:
                gex_data[strike]['put_gex'] += adjusted_gex
                
            gex_data[strike]['total_gex'] += adjusted_gex
            total_gex += adjusted_gex
            contracts += 1
    
        self.log(f"SPX: {spot}, Contracts: {contracts}, Total GEX: ${total_gex:,.0f}")
        self.export_data(gex_data, spot, total_gex)
        
    def export_data(self, gex_data, spot, total_gex):
        strikes = sorted(gex_data.keys())
        
        if False:
            export_data = {
                'metadata': {
                    'timestamp': self.time.isoformat(),
                    'spot_price': float(spot),
                    'total_gamma_exposure': float(total_gex),
                    'num_strikes': len(strikes)
                },
                'strike_data': [{
                    'strike': float(s),
                    'total_gex': float(gex_data[s]['total_gex']),
                    'call_gex': float(gex_data[s]['call_gex']),
                    'put_gex': float(gex_data[s]['put_gex']),
                    'distance_from_spot': float(s - spot)
                } for s in strikes]
            }
        if True:
            export_data = {
                'timestamp': self.time.isoformat(),
                'price': float(spot),
                'total_naive_gex': float(total_gex),
            }
        try:
            success = self.object_store.save(self.object_open_store_key, json.dumps(export_data))
            self.log(f"{'✓' if success else '✗'} Export: {len(strikes)} strikes")
        except Exception as e:
            self.log(f"Export error: {e}")
            
        # Log top 3 GEX strikes
        top_strikes = sorted(gex_data.items(), key=lambda x: abs(x[1]['total_gex']), reverse=True)[:3]
        for i, (strike, data) in enumerate(top_strikes):
            self.log(f"{i+1}. {strike}: ${data['total_gex']:,.0f}")

    def on_end_of_algorithm(self):
        self.log(f"Complete. ObjectStore key: {self.object_open_store_key}")
        self.log(f"Complete. ObjectStore key: {self.object_open_store_key}")