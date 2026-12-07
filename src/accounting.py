"""Credential-free request accounting; unknown prices are never treated as zero."""
def usage_record(provider, model, data, elapsed):
    usage=data.get("usage") or {}
    return {"provider":provider,"model":model,"input_tokens":usage.get("prompt_tokens",usage.get("input_tokens")),"output_tokens":usage.get("completion_tokens",usage.get("output_tokens")),"seconds":round(elapsed,3)}

def estimate_cost(record,input_per_million=None,output_per_million=None):
    values=(record.get("input_tokens"),record.get("output_tokens"),input_per_million,output_per_million)
    if any(v is None for v in values):return None
    if any(v<0 for v in values):raise ValueError("Usage and rates must be nonnegative")
    return (values[0]*values[2]+values[1]*values[3])/1_000_000
