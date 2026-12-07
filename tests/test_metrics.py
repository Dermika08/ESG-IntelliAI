from document_processing.metric_extractor import extract_metric_candidates
def test_scope3_mapping_has_provenance():
    data={"tables":[{"page":77,"table":2,"row":9,"cells":["Total Scope 3 emissions","tCO2e","1,000","900*"]}]}
    result=extract_metric_candidates(data,"sample.pdf")
    assert len(result)==1
    assert result[0]["metric"]=="scope_3_emissions"
    assert result[0]["value"]==1000
    assert result[0]["source_page"]==77
    assert result[0]["verification_status"]=="Needs review"
