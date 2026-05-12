import math

import numpy as np
import pytest

from app.services.data_pipeline.types import Float
from app.services.expression_parser.parser import compile_safe_expr, make_numeric_f


def _eval(expr: str, t: float = 0.0) -> Float:
    return make_numeric_f(compile_safe_expr(expr))(Float(t))


# ----- accepted expressions -----


def test_compiles_simple_constant():
    assert _eval("1.5") == 1.5


def test_evaluates_arithmetic_with_t():
    assert _eval("t + 2", t=3.0) == 5.0
    assert _eval("t * t - 1", t=4.0) == 15.0
    assert _eval("(t + 1) / 2", t=5.0) == 3.0
    assert _eval("-t", t=2.0) == -2.0
    assert _eval("+t", t=2.0) == 2.0


def test_supports_power_operator():
    assert _eval("t ** 3", t=2.0) == 8.0


@pytest.mark.parametrize(
    "expr,t,expected",
    [
        ("sin(t)", math.pi / 2, 1.0),
        ("cos(t)", 0.0, 1.0),
        ("tan(t)", 0.0, 0.0),
        ("asin(t)", 1.0, math.pi / 2),
        ("acos(t)", 1.0, 0.0),
        ("atan(t)", 0.0, 0.0),
        ("sinh(t)", 0.0, 0.0),
        ("cosh(t)", 0.0, 1.0),
        ("tanh(t)", 0.0, 0.0),
        ("exp(t)", 0.0, 1.0),
        ("log(t)", 1.0, 0.0),
        ("log10(t)", 100.0, 2.0),
        ("sqrt(t)", 9.0, 3.0),
        ("pow(t, 3)", 2.0, 8.0),
        ("fabs(t)", -3.5, 3.5),
        ("floor(t)", 2.7, 2.0),
        ("ceil(t)", 2.3, 3.0),
        ("abs(t)", -4.0, 4.0),
        ("min(t, 1)", 5.0, 1.0),
        ("max(t, 1)", 5.0, 5.0),
    ],
)
def test_allowed_functions(expr: str, t: float, expected: float):
    assert _eval(expr, t=t) == pytest.approx(expected)


def test_constants_pi_and_e():
    assert _eval("pi") == pytest.approx(math.pi)
    assert _eval("e") == pytest.approx(math.e)


def test_returns_numpy_float64():
    result = _eval("1.0 + 2.0")
    assert isinstance(result, np.float64)


def test_compose_expressions():
    # sin(pi/2)^2 + cos(pi/2)^2 == 1
    val = _eval("sin(pi/2)**2 + cos(pi/2)**2")
    assert val == pytest.approx(1.0)


# ----- rejected expressions (parse-time) -----


@pytest.mark.parametrize(
    "expr",
    [
        "",  # empty
        "   ",  # whitespace only
        "1 +",  # syntax error
        "(",
        "1 = 2",
    ],
)
def test_rejects_invalid_syntax(expr: str):
    with pytest.raises(ValueError):
        compile_safe_expr(expr)


def test_rejects_unknown_name():
    with pytest.raises(ValueError, match="Name not allowed"):
        compile_safe_expr("x + 1")
    with pytest.raises(ValueError, match="Name not allowed"):
        compile_safe_expr("foo")


def test_rejects_unknown_function_call():
    with pytest.raises(ValueError, match="Function not allowed"):
        compile_safe_expr("print(t)")
    with pytest.raises(ValueError, match="Function not allowed"):
        compile_safe_expr("__import__('os')")


def test_rejects_attribute_access():
    # ast.Attribute is not in the allowed nodes list
    with pytest.raises(ValueError, match="Disallowed syntax"):
        compile_safe_expr("t.real")
    # attribute call is caught by the Call check (Attribute func != Name)
    with pytest.raises(ValueError, match="Function not allowed"):
        compile_safe_expr("(1).bit_length()")


def test_rejects_subscript():
    with pytest.raises(ValueError, match="Disallowed syntax"):
        compile_safe_expr("[1,2,3][0]")


def test_rejects_comparison_and_boolean_ops():
    with pytest.raises(ValueError, match="Disallowed syntax"):
        compile_safe_expr("t > 0")
    with pytest.raises(ValueError, match="Disallowed syntax"):
        compile_safe_expr("t and 1")


def test_rejects_lambda_and_comprehension():
    with pytest.raises(ValueError, match="Disallowed syntax"):
        compile_safe_expr("lambda: 0")
    with pytest.raises(ValueError, match="Disallowed syntax"):
        compile_safe_expr("[t for _ in range(1)]")


def test_rejects_string_method_call():
    # attribute call on a string literal — caught as disallowed Call
    with pytest.raises(ValueError, match="Function not allowed"):
        compile_safe_expr("'b'.upper()")


# ----- runtime behavior -----


def test_t_value_actually_propagates_between_calls():
    """Regression test: the closure reuses one locals dict across invocations.
    Each call must observe the new t, not a cached one."""
    f = make_numeric_f(compile_safe_expr("t * 2"))
    assert f(Float(1.0)) == 2.0
    assert f(Float(5.0)) == 10.0
    assert f(Float(-3.0)) == -6.0
    # interleaved calls should not see stale t either
    assert f(Float(0.0)) == 0.0


def test_constant_expression_ignores_t():
    f = make_numeric_f(compile_safe_expr("42"))
    assert f(Float(0.0)) == 42.0
    assert f(Float(1e9)) == 42.0


def test_division_by_zero_raises_at_eval_time():
    # Behavior depends on the restricted eval globals; we just require it
    # surfaces an exception rather than silently producing junk.
    f = make_numeric_f(compile_safe_expr("1 / t"))
    with pytest.raises(Exception):
        f(Float(0.0))


def test_make_numeric_f_rejects_codeobj_with_unknown_names_after_compile():
    """compile_safe_expr already guards co_names, but make_numeric_f is the
    last line of defense. Build a raw codeobj that references an unknown name."""
    codeobj = compile("undeclared + 1", "<test>", "eval")
    with pytest.raises(ValueError, match="Unknown names"):
        make_numeric_f(codeobj)
