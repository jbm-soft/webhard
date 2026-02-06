import threading, time, traceback
class PromotionScheduler:
    def __init__(self, run_callback):
        self.run_callback = run_callback
        self._stop=False; self._th=None
    def start(self, interval_sec=1800):
        if self._th and self._th.is_alive(): return
        self._stop=False
        def loop():
            while not self._stop:
                try: self.run_callback()
                except Exception: traceback.print_exc()
                for _ in range(interval_sec):
                    if self._stop: break
                    time.sleep(1)
        self._th = threading.Thread(target=loop, daemon=True)
        self._th.start()
    def stop(self):
        self._stop=True
