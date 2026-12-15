from pathlib import Path
import tomllib

c = tomllib.loads((Path(__file__).parents[1] / "config.toml").read_text())
fit = c["fit"]


def test_def_1():
    assert c["board"] == [[-78.65,224.84],[78.83,201.98],[-78.65,69.9],[78.83,69.9]]
