# NETRA OWASP LLM Top 10 & MITRE ATLAS Classifier (Mojo 1.0)
#
# Run demo:   mojo run mojo/classifier.mojo
# Run tests:  mojo test mojo/classifier.mojo

from collections import Dict, List


fn _count_hits(text: String, keywords: List[String]) -> Int:
    var lowered = text.lower()
    var hits = 0
    for i in range(len(keywords)):
        if keywords[i] in lowered:
            hits += 1
    return hits


fn _score(hits: Int) -> Float64:
    if hits <= 0:
        return 0.0
    var raw = 0.45 + 0.18 * Float64(hits)
    if raw > 0.99:
        return 0.99
    return raw


fn classify(incident_text: String) -> Dict[String, Float64]:
    """Map incident text to OWASP LLM Top 10 (LLM01-LLM10) and MITRE ATLAS IDs."""
    var result = Dict[String, Float64]()

    var rules = List[Tuple[String, List[String]]]()
    rules.append(("LLM01", List[String]("prompt injection", "deepfake", "synthetic video", "synthetic audio", "voice clone", "impersonat", "jailbreak")))
    rules.append(("LLM02", List[String]("insecure output", "xss", "chatbot", "advised", "anticoagulant", "clinical", "unvalidated")))
    rules.append(("LLM03", List[String]("poison", "bias", "discriminat", "scorecard", "down-rank", "proxy feature", "apr", "loan", "credit")))
    rules.append(("LLM04", List[String]("denial of service", "dos", "exhaust", "timeout", "token flood")))
    rules.append(("LLM05", List[String]("supply chain", "watermark", "liveness", "vendor", "document generator", "pretrained")))
    rules.append(("LLM06", List[String]("sensitive", "disclos", "aadhaar", "identity", "biometric", "personal data", "kyc", "leak")))
    rules.append(("LLM07", List[String]("plugin", "tool call", "unauthenticated", "api key")))
    rules.append(("LLM08", List[String]("excessive agency", "braked", "autonomous", "driver assist", "control", "actuat", "transfer")))
    rules.append(("LLM09", List[String]("hallucinat", "overreliance", "citation", "non-existent", "watch-list", "false arrest", "misdiagnos", "facial recognition")))
    rules.append(("LLM10", List[String]("model theft", "weights", "extract", "distill", "replica")))
    rules.append(("AML.T0020", List[String]("poison", "bias", "training data", "scorecard")))
    rules.append(("AML.T0024", List[String]("identity", "exfiltrat", "aadhaar", "secret", "treasury", "clone")))
    rules.append(("AML.T0031", List[String]("erode", "discriminat", "mislead", "integrity", "apr", "ranker")))
    rules.append(("AML.T0041", List[String]("evade", "watch-list", "mismatch", "facial recognition")))
    rules.append(("AML.T0043", List[String]("craft adversarial", "synthetic", "deepfake", "clone", "prompt")))
    rules.append(("AML.T0046", List[String]("spam", "amplif", "recommender", "forward")))
    rules.append(("AML.T0047", List[String]("hallucinat", "malicious output", "misdiagnos", "braked", "chatbot")))
    rules.append(("AML.T0048", List[String]("societal harm", "election", "riot", "crowd", "fraud", "arrest", "25 crore")))

    for i in range(len(rules)):
        var code = rules[i][0]
        var keywords = rules[i][1]
        var hits = _count_hits(incident_text, keywords)
        if hits > 0:
            result[code] = _score(hits)

    return result


fn test_classify_deepfake_election() raises:
    var scores = classify("Synthetic video deepfake voice clone circulated before election poll")
    if "LLM01" not in scores:
        raise Error("expected LLM01 for synthetic election video")
    if "AML.T0048" not in scores:
        raise Error("expected AML.T0048 for election societal harm")
    if scores["LLM01"] <= 0.45:
        raise Error("expected LLM01 score > 0.45")


fn test_classify_credit_bias() raises:
    var scores = classify("Credit loan scorecard bias discriminated against tenant cultivators")
    if "LLM03" not in scores:
        raise Error("expected LLM03 for credit-scoring bias")
    if "AML.T0020" not in scores:
        raise Error("expected AML.T0020 for training data bias")


fn main() raises:
    var sample = "Synthetic video deepfake voice clone of a candidate circulated before polling; ₹25 crore fraud risk"
    var scores = classify(sample)
    print("NETRA Mojo classifier demo:")
    for entry in scores.items():
        print(" ", entry[].key, "->", entry[].value)
    test_classify_deepfake_election()
    test_classify_credit_bias()
    print("All classifier checks passed.")
