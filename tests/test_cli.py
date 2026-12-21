from project import main, parse_args


def test_parse_price_command():
    args = parse_args(["--offline", "price", "bitcoin", "--quote", "USD"])
    assert args.command == "price"
    assert args.offline is True


def test_cli_offline_convert(capsys, tmp_path):
    code = main(["--offline", "--db-path", str(tmp_path / "db.sqlite3"),
                 "convert", "1000", "KES", "USD"])
    output = capsys.readouterr().out
    assert code == 0
    assert "6.5000 USD" in output


def test_cli_risk(capsys, tmp_path):
    code = main(["--db-path", str(tmp_path / "db.sqlite3"), "risk",
                 "--entry", "100", "--stop", "95", "--target", "115", "--quantity", "2"])
    output = capsys.readouterr().out
    assert code == 0
    assert "1:3" in output


def test_cli_invalid_risk_returns_error(capsys, tmp_path):
    code = main(["--db-path", str(tmp_path / "db.sqlite3"), "risk",
                 "--entry", "100", "--stop", "100", "--target", "115"])
    assert code == 2
    assert "error:" in capsys.readouterr().out
