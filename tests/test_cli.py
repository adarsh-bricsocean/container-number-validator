import json

from container_number_validator.cli import main


def test_cli_valid_number(capsys):
    assert main(["CSQU3054383"]) == 0
    out = capsys.readouterr().out
    assert "CSQU3054383: VALID" in out
    assert "owner=CSQ" in out


def test_cli_multiple_numbers_one_invalid(capsys):
    assert main(["CSQU3054383", "CSQU3054384"]) == 1
    out = capsys.readouterr().out
    assert "CSQU3054383: VALID" in out
    assert "CSQU3054384: INVALID" in out
    assert "expected 3, got 4" in out


def test_cli_type_decoding(capsys):
    assert main(["--type", "22G1", "--type", "45R1"]) == 0
    out = capsys.readouterr().out
    assert "22G1: 20 ft, 8 ft 6 in high, general purpose container" in out
    assert "45R1: 40 ft high cube" in out


def test_cli_bad_type_code(capsys):
    assert main(["--type", "99X1"]) == 1
    assert "INVALID TYPE CODE" in capsys.readouterr().err


def test_cli_json_output(capsys):
    assert main(["--json", "CSQU3054383", "--type", "42G1"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["numbers"][0]["valid"] is True
    assert payload["numbers"][0]["owner_code"] == "CSQ"
    assert payload["types"][0]["code"] == "42G1"


def test_cli_reads_stdin(capsys, monkeypatch):
    import io

    monkeypatch.setattr("sys.stdin", io.StringIO("CSQU3054383\nMSKU1234565\n"))
    assert main([]) == 0
    out = capsys.readouterr().out
    assert out.count("VALID") == 2
