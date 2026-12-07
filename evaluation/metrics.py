def evaluate(predictions, ground_truth, tolerance=0.0):
    """Ground truth rows: metric, expected_value; predictions: metric, value."""
    truth={}
    for row in ground_truth:
        truth[row["metric"]]=float(row["expected_value"])
    pred={}
    for row in predictions:
        pred.setdefault(row["metric"],[]).append(float(row["value"]))
    tp=0; matched=0; correct=0
    for metric,expected in truth.items():
        if metric in pred:
            matched+=1
            if any(abs(v-expected)<=float(tolerance) for v in pred[metric]):
                tp+=1; correct+=1
    precision=tp/max(sum(len(v) for v in pred.values()),1)
    recall=tp/max(len(truth),1)
    f1=2*precision*recall/max(precision+recall,1e-12)
    return {"ground_truth_count":len(truth),"predicted_metric_count":sum(len(v) for v in pred.values()),
      "matched_metric_count":matched,"correct_within_tolerance":correct,
      "extraction_precision":precision,"extraction_recall":recall,"extraction_f1":f1,
      "value_accuracy":correct/max(len(truth),1),
      "evidence_coverage":sum(1 for p in predictions if p.get("source_page") or p.get("source_table"))/max(len(predictions),1),
      "validation_pass_rate":sum(1 for p in predictions if p.get("verification_status")=="Verified")/max(len(predictions),1)}
