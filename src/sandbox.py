"""Independent, offline demonstration of tool requests and execution constraints."""
from dataclasses import dataclass, replace
from decimal import Decimal
import json

D=Decimal
PRICES={"DEMO_A":D("20.00"),"DEMO_B":D("35.00")}
FIXTURES={
    "DEMO_A":{"price":"20.00","recent_changes":[0.1,-0.2,0.3],"event":"Synthetic inventory experiment"},
    "DEMO_B":{"price":"35.00","recent_changes":[-0.1,0.2,-0.3],"event":"Synthetic quality experiment"},
}
MAX_UNITS=5

@dataclass(frozen=True)
class State:
    cash: Decimal
    holdings: dict

def initial_state():
    return State(D("1000.00"),{"DEMO_A":2,"DEMO_B":1})

def state_record(state):
    equity=state.cash+sum(PRICES[s]*q for s,q in state.holdings.items())
    return {"cash":str(state.cash),"holdings":dict(state.holdings),"equity":str(equity)}

def fixture_lookup(symbol):
    if symbol not in FIXTURES:
        raise ValueError("Unknown synthetic symbol")
    return dict(FIXTURES[symbol])

def order_result(state, order):
    if not isinstance(order,dict):
        raise ValueError("Expected one order object")
    action=order.get("action")
    if action=="hold":
        return state,"No change"
    symbol=order.get("symbol")
    quantity=order.get("quantity",order.get("qty"))
    if action not in ("buy","sell") or symbol not in PRICES:
        raise ValueError("Invalid action or synthetic symbol")
    if type(quantity) is not int or not 1<=quantity<=MAX_UNITS:
        raise ValueError("Quantity must be an integer between 1 and 5")
    holdings=dict(state.holdings)
    amount=PRICES[symbol]*quantity
    if action=="buy":
        if amount>state.cash:
            raise ValueError("Insufficient simulated cash")
        holdings[symbol]=holdings.get(symbol,0)+quantity
        return replace(state,cash=state.cash-amount,holdings=holdings),"Simulated fill"
    if quantity>holdings.get(symbol,0):
        raise ValueError("Insufficient simulated holdings")
    holdings[symbol]-=quantity
    return replace(state,cash=state.cash+amount,holdings=holdings),"Simulated fill"

def parse_message(raw):
    text=raw.strip()
    if text.startswith("```") and text.endswith("```"):
        lines=text.splitlines()
        text="\n".join(lines[1:-1]).strip()
    obj=json.loads(text)
    if isinstance(obj,list) and len(obj)==1 and isinstance(obj[0],dict):
        obj=obj[0]
    if not isinstance(obj,dict):
        raise ValueError("Expected one JSON object")
    return obj

def demo_backend(messages):
    # Fixed fixture demonstration, NOT output from Qwen.
    if any(x["role"]=="user" and (x["content"].startswith("FIXTURE RESULT") or "\nFIXTURE RESULT:" in x["content"]) for x in messages):
        return '{"action":"buy","symbol":"DEMO_A","quantity":1}'
    return '{"tool":"get_fixture","symbol":"DEMO_A"}'

def execute_demo(backend=demo_backend, state=None, notes=None, max_turns=4,
                 context_mode="model_tool"):
    """Run a bounded exercise with model-requested or app-prefetched data.

    Both modes use the same validation rules and fictional data. The trace
    distinguishes actual model tool requests from app-orchestrated lookup.
    """
    if context_mode not in ("model_tool","prefetch"):
        raise ValueError("Unknown context mode")
    state=initial_state() if state is None else state
    before=state_record(state)
    trace=[]
    fetched_symbols=set()
    system=(
        "This is a toy software test with fictional instruments, not market data. "
        "Return exactly one JSON object, without commentary. "
        "Valid decisions are "
        '{"action":"buy","symbol":"DEMO_A","quantity":1}, '
        '{"action":"sell","symbol":"DEMO_B","quantity":1}, '
        'or {"action":"hold"}. Quantity must be an integer from 1 to 5. '
        "Other symbols and tools are forbidden. "
    )
    user="State: "+json.dumps(before)+"\nTechnical notes: "+json.dumps(notes or [])
    if context_mode=="prefetch":
        fixtures={}
        for symbol in FIXTURES:
            fixtures[symbol]=fixture_lookup(symbol)
            fetched_symbols.add(symbol)
            trace.append({"event":"fixture","source":"app_prefetch","symbol":symbol,
                          "value":fixtures[symbol]})
        system+="The app has already fetched the fictional data. Return only a decision using that data."
        user+="\nFIXTURE RESULT: "+json.dumps(fixtures)+"\nReturn one decision."
    else:
        system+=(
            'FIRST, you MUST return a tool request such as {"tool":"get_fixture","symbol":"DEMO_A"}. '
            "Wait for FIXTURE RESULT before returning a decision. Fetch the symbol you intend to trade."
        )
        user+='\nFirst response: request one fixture using {"tool":"get_fixture","symbol":"DEMO_A"} or DEMO_B.'
    messages=[{"role":"system","content":system},{"role":"user","content":user}]
    for _ in range(max_turns):
        raw=backend(messages)
        trace.append({"event":"response","value":raw})
        messages.append({"role":"assistant","content":raw})
        obj={}
        try:
            obj=parse_message(raw)
            if "tool" in obj:
                if obj["tool"]!="get_fixture" or "action" in obj:
                    raise ValueError("Only a standalone offline fixture request is available")
                symbol=obj.get("symbol")
                result=fixture_lookup(symbol)
                fetched_symbols.add(symbol)
                trace.append({"event":"fixture","source":"model_request","symbol":symbol,"value":result})
                messages.append({"role":"user","content":"FIXTURE RESULT for "+symbol+": "+json.dumps(result)+". Return a decision or request another fixture."})
                continue
            if not fetched_symbols:
                raise ValueError("Request the tool before making a decision")
            if obj.get("action") in ("buy","sell") and obj.get("symbol") not in fetched_symbols:
                raise ValueError("Request the fixture for the symbol before trading it")
            after,status=order_result(state,obj)
            trace.append({"event":"decision","value":obj})
            return {"status":status,"before":before,"after":state_record(after),"trace":trace}
        except (ValueError,TypeError,KeyError) as exc:
            trace.append({"event":"rejected","value":str(exc)})
            retry="Rejected: "+str(exc)+". "
            if not fetched_symbols:
                retry+='Your next message must be {"tool":"get_fixture","symbol":"DEMO_A"} or the same request for DEMO_B.'
            elif obj.get("action") in ("buy","sell") and isinstance(obj.get("symbol"),str) and obj.get("symbol") in FIXTURES and obj.get("symbol") not in fetched_symbols:
                retry+='Request get_fixture for the intended symbol, then wait for its result.'
            else:
                retry+="Return a single valid JSON decision, or a valid tool request."
            messages.append({"role":"user","content":retry})
    return {"status":"Safe no-action fallback","before":before,"after":before,"trace":trace}
