import json
import unittest
from decimal import Decimal
from src.sandbox import initial_state, order_result, execute_demo, parse_message, State
from src.retrieval import rank, cards
from src.summary import summary

class SandboxTests(unittest.TestCase):
    def test_demo(self):
        r=execute_demo()
        self.assertEqual(r["status"],"Simulated fill")
        self.assertEqual(r["before"]["equity"],r["after"]["equity"])
        self.assertEqual(r["after"]["holdings"]["DEMO_A"],3)
        self.assertTrue(any(t["event"]=="fixture" for t in r["trace"]))
    def test_oversell(self):
        with self.assertRaises(ValueError):
            order_result(initial_state(),{"action":"sell","symbol":"DEMO_A","qty":3})
    def test_invalid_amounts(self):
        for qty in (0,-1,True,1.5,6):
            with self.assertRaises(ValueError):
                order_result(initial_state(),{"action":"buy","symbol":"DEMO_A","qty":qty})
    def test_invalid_symbol(self):
        with self.assertRaises(ValueError):
            order_result(initial_state(),{"action":"buy","symbol":"UNKNOWN","qty":1})
    def test_insufficient_cash(self):
        with self.assertRaises(ValueError):
            order_result(State(Decimal("1"),{}),{"action":"buy","symbol":"DEMO_A","qty":1})
    def test_invalid_json_stops(self):
        r=execute_demo(lambda _: "not json")
        self.assertEqual(r["status"],"Safe no-action fallback")
        self.assertEqual(r["before"],r["after"])
    def test_requires_tool(self):
        r=execute_demo(lambda _: '{"action":"buy","symbol":"DEMO_A","qty":1}')
        self.assertEqual(r["status"],"Safe no-action fallback")
    def test_prefetch_buy(self):
        def backend(messages):
            self.assertIn("FIXTURE RESULT",messages[-1]["content"])
            self.assertIn("DEMO_B",messages[-1]["content"])
            return '{"action":"buy","symbol":"DEMO_A","quantity":1}'
        r=execute_demo(backend,context_mode="prefetch")
        self.assertEqual(r["status"],"Simulated fill")
        self.assertEqual(r["after"]["cash"],"980.00")
        self.assertEqual([t["source"] for t in r["trace"] if t["event"]=="fixture"],["app_prefetch","app_prefetch"])
        self.assertEqual(r["before"]["equity"],r["after"]["equity"])
    def test_prefetched_hold(self):
        r=execute_demo(lambda _: '{"action":"hold"}',context_mode="prefetch")
        self.assertEqual(r["status"],"No change")
        self.assertEqual(r["before"],r["after"])
    def test_prefetch_invalid_order_still_blocked(self):
        r=execute_demo(lambda _: '{"action":"sell","symbol":"DEMO_A","quantity":5}',context_mode="prefetch")
        self.assertEqual(r["status"],"Safe no-action fallback")
        self.assertEqual(r["before"],r["after"])
    def test_prefetch_malformed_json(self):
        r=execute_demo(lambda _: 'not JSON',context_mode="prefetch")
        self.assertEqual(r["status"],"Safe no-action fallback")
        self.assertEqual(r["before"],r["after"])
    def test_strict_wrong_symbol_blocked(self):
        outputs=iter(['{"tool":"get_fixture","symbol":"DEMO_A"}']+
                     ['{"action":"buy","symbol":"DEMO_B","quantity":1}']*3)
        r=execute_demo(lambda _: next(outputs))
        self.assertEqual(r["status"],"Safe no-action fallback")
        self.assertEqual(r["trace"][1]["source"],"model_request")
    def test_strict_valid_tool_and_hold(self):
        outputs=iter(['{"tool":"get_fixture","symbol":"DEMO_A"}','{"action":"hold"}'])
        r=execute_demo(lambda _: next(outputs))
        self.assertEqual(r["status"],"No change")
    def test_prefetched_fenced_json(self):
        fence=chr(96)*3
        r=execute_demo(lambda _: fence+'json\n{"action":"buy","symbol":"DEMO_A","quantity":1}\n'+fence,context_mode="prefetch")
        self.assertEqual(r["status"],"Simulated fill")
    def test_one_order_list(self):
        self.assertEqual(parse_message('[{"action":"hold"}]'),{"action":"hold"})
    def test_block_multiple_orders(self):
        with self.assertRaises(ValueError):
            parse_message('[{"action":"hold"},{"action":"hold"}]')

class EvidenceTests(unittest.TestCase):
    def test_summary(self):
        s=summary()
        self.assertEqual((s["runs"],s["iterations"],s["orders"],s["reflections"]),(6,480,311,194))
        self.assertEqual(s["return_percent"],Decimal("0.25529"))
    def test_hybrid(self):
        r=rank([10,0],[-1,1],2)
        self.assertEqual([x[0] for x in r],[1,0])
        self.assertAlmostEqual(r[0][1],.7)
    def test_notes(self):
        self.assertEqual(len({c["id"] for c in cards()}),len(cards()))
if __name__=="__main__":
    unittest.main()
