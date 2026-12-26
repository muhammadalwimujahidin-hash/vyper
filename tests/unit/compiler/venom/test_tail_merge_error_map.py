import pytest

from vyper.compiler import compile_code
from vyper.compiler.settings import OptimizationLevel, Settings

CASES = [
    # source, error labels which must all survive into the runtime error map
    (
        """
@external
def f(a: bool, b: bool):
    if a:
        raise
    assert b
""",
        {"user raise", "user assert"},
    ),
    (
        """
@external
def f(a: bool, b: bool):
    if a:
        raise UNREACHABLE
    assert b, UNREACHABLE
""",
        {"raise unreachable", "assert unreachable"},
    ),
]


@pytest.mark.parametrize("source,labels", CASES)
def test_tail_merge_keeps_error_labels(source, labels):
    settings = Settings(optimize=OptimizationLevel.O3, experimental_codegen=True)
    out = compile_code(source, output_formats=["source_map_runtime"], settings=settings)
    assert labels <= set(out["source_map_runtime"]["error_map"].values())
