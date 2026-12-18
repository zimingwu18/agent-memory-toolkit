def test_synthetic_demo():
    from pathlib import Path
    from agent_memory_toolkit import compare, evaluate
    from agent_memory_toolkit.records import read_cases

    examples = Path(__file__).resolve().parents[1] / "examples"
    base = read_cases(examples / "baseline.jsonl")
    alt = read_cases(examples / "candidate.jsonl")
    score = evaluate(base)["summary"]
    assert score["token_f1"] == {"mean": .25, "n": 4}
    assert score["all_evidence_recall"]["mean"] == .5
    assert score["answer_status"] == {"stop": 3, "length": 1}
    paired = compare(base, alt, seed=9, resamples=500)["summary"]
    assert paired["paired_token_f1_delta"] == .75
    assert paired["outcomes"] == {"improved": 3, "degraded": 0, "unchanged": 1}
    assert paired["paired_bootstrap_ci95"] == [.5, 1.0]


def test_validation_and_pairing():
    import pytest
    from agent_memory_toolkit import compare, evaluate
    from agent_memory_toolkit.records import Case

    case = Case.from_record(dict(id="a", answer="", references=["A"]))
    assert evaluate([case])["summary"]["answer_status"] == {"empty": 1}
    assert evaluate([case])["summary"]["evidence_recall"] == {"mean": None, "n": 0}
    assert compare([case], [case])["summary"]["paired_bootstrap_ci95"] is None
    with pytest.raises(ValueError, match="provide both"):
        Case.from_record(dict(id="a", answer="A", references=["A"], evidence_ids=["e"]))
    with pytest.raises(ValueError, match="share groups"):
        compare([case], [Case.from_record(dict(id="a", group="b", answer="A", references=["A"]))])
    with pytest.raises(ValueError, match="duplicate"):
        evaluate([case, case])


def test_cli_keeps_input_intact(tmp_path, capsys):
    import pytest
    from agent_memory_toolkit.cli import main

    source = tmp_path / "source.jsonl"
    payload = '{"id":"x","answer":"OK","references":["ok"]}\n'
    source.write_text(payload, encoding="utf-8")
    assert main(["score", str(source)]) == 0
    assert '"token_f1"' in capsys.readouterr().out
    with pytest.raises(SystemExit) as exc:
        main(["score", str(source), "--output", str(source)])
    assert exc.value.code == 2
    assert source.read_text(encoding="utf-8") == payload
