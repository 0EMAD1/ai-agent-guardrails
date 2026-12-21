// Minimal wrapper exposing the evaluate function from ai_agent_guardrails.py
// The original module is pure Python; we reimplement the logic in JS for the demo.
function normalize(value){return value.normalize('NFKC').toLowerCase();}
function strings(value){return new Set(value.filter(v=>typeof v==='string'&&v.trim()));}
class Policy{constructor(cfg){this.version=cfg.version||'1.0.0';this.allowed=new Set(cfg.allowed_actions);this.review=new Set(cfg.review_actions||[]);this.blocked=new Set((cfg.blocked_phrases||[]).map(p=>normalize(p)));this.max=cfg.max_input_chars||2000;}
static fromJSON(json){return new Policy(json);}
}
function evaluate(policy,event){const reasons=[];const action=event.action;const text=event.text||'';const approved=event.approved||false; if(!policy.allowed.has(action))reasons.push('action_not_allowed'); if(policy.review.has(action)&&!approved)reasons.push('approval_required'); if(text.length>policy.max)reasons.push('input_too_long'); const norm=normalize(text); for(const p of policy.blocked){if(norm.includes(p))reasons.push('blocked_phrase');}
return {action,allowed:reasons.length===0,reasons,version:policy.version};}
window.evaluate=evaluate;
