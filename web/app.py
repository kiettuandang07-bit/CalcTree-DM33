import importlib
import json
import pkgutil
import streamlit as st
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
import core

st.set_page_config(page_title="CalcTree — Đề tài 33", page_icon="🌳", layout="wide")

st.markdown(
    """
    <style>
      .stApp { background: #f4f6f9; }
      section[data-testid="stSidebar"] { background: #0f242c; }
      section[data-testid="stSidebar"] label,
      section[data-testid="stSidebar"] p,
      section[data-testid="stSidebar"] h1,
      section[data-testid="stSidebar"] h2,
      section[data-testid="stSidebar"] h3,
      section[data-testid="stSidebar"] .stCaption {
        color: #e6eef2 !important;
      }
      section[data-testid="stSidebar"] button {
        background: #f1f5f9 !important;
        color: #0f242c !important;
        border: 1px solid #cbd5e1 !important;
        font-weight: 600 !important;
      }
      section[data-testid="stSidebar"] button:hover {
        background: #ccfbf1 !important;
        border-color: #0f766e !important;
      }
      .badge {
        display: inline-block;
        font-size: 0.75rem;
        font-weight: 700;
        color: #0f766e;
        background: #ccfbf1;
        padding: 3px 10px;
        border-radius: 999px;
        margin-bottom: 6px;
      }
      div.stButton > button[kind="primary"] {
        background: #0f766e;
        border: none;
        font-weight: 600;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def find_attr(name, default=None):
    preferred = [
        "core.parser", "core.ast", "core.eval", "core.evaluator",
        "core.traverse", "core.traversal", "core.diff", "core.differentiate", "core.simplify",
    ]
    for mod_name in preferred:
        try:
            m = importlib.import_module(mod_name)
            if hasattr(m, name):
                return getattr(m, name)
        except Exception:
            pass
    for _, mod_name, _ in pkgutil.iter_modules(core.__path__, "core."):
        try:
            m = importlib.import_module(mod_name)
            if hasattr(m, name):
                return getattr(m, name)
        except Exception:
            pass
    return default


parse_expr = find_attr("parse_expr")
eval_expr = find_attr("eval_expr")
traverse = find_attr("traverse")
diff_expr = find_attr("diff_expr")
simplify_expr = find_attr("simplify_expr", lambda x: x)
ParseError = find_attr("ParseError", Exception)
Const = find_attr("Const")
Var = find_attr("Var")
Binary = find_attr("Binary")

if "expr_text" not in st.session_state:
    st.session_state.expr_text = "(x^2 + 1) * sin(x)"


def get_children(node):
    if node is None:
        return []
    children = []
    for attr in ("left", "right", "arg", "operand", "child"):
        val = getattr(node, attr, None)
        if val is not None:
            children.append(val)
    args = getattr(node, "args", None)
    if isinstance(args, (list, tuple)):
        children.extend(args)
    return children


def count_nodes(node) -> int:
    if node is None:
        return 0
    return 1 + sum(count_nodes(c) for c in get_children(node))


def tree_depth(node) -> int:
    if node is None:
        return 0
    ch = get_children(node)
    if not ch:
        return 1
    return 1 + max(tree_depth(c) for c in ch)


def node_label(node) -> str:
    if Const is not None and isinstance(node, Const):
        v = getattr(node, "value", node)
        return f"{v:g}" if isinstance(v, (int, float)) else str(v)
    if Var is not None and isinstance(node, Var):
        return str(getattr(node, "name", "x"))
    if Binary is not None and isinstance(node, Binary):
        return str(getattr(node, "op", "op"))
    for attr in ("op", "name", "func", "value"):
        if hasattr(node, attr):
            return str(getattr(node, attr))
    return type(node).__name__


def to_dot(node, counter=None):
    if counter is None:
        counter = [0]
    nid = f"n{counter[0]}"
    counter[0] += 1
    lbl = node_label(node).replace('"', '\\"')
    children = get_children(node)

    if not children:
        color = "#dcfce7" if lbl.isalpha() else "#e0f2fe"
        shape = "circle" if lbl.isalpha() else "box"
        return nid, [f'  {nid} [label="{lbl}", shape={shape}, style=filled, fillcolor="{color}"];']

    lines = [f'  {nid} [label="{lbl}", shape=ellipse, style=filled, fillcolor="#fef3c7"];']
    for ch in children:
        cid, clines = to_dot(ch, counter)
        lines.extend(clines)
        lines.append(f"  {nid} -> {cid};")
    return nid, lines


def build_graphviz(root) -> str:
    _, lines = to_dot(root)
    return 'digraph AST {\n  rankdir=TB;\n  node [fontname="Helvetica"];\n' + "\n".join(lines) + "\n}"


def ast_to_infix(node) -> str:
    if node is None:
        return ""
    if Const is not None and isinstance(node, Const):
        v = getattr(node, "value", node)
        return f"{v:g}" if isinstance(v, (int, float)) else str(v)
    if Var is not None and isinstance(node, Var):
        return str(getattr(node, "name", "x"))
    if Binary is not None and isinstance(node, Binary):
        op = getattr(node, "op", "?")
        return f"({ast_to_infix(node.left)} {op} {ast_to_infix(node.right)})"
    if hasattr(node, "func") and hasattr(node, "args"):
        return f"{node.func}({', '.join(ast_to_infix(a) for a in node.args)})"
    if hasattr(node, "op") and hasattr(node, "arg"):
        return f"{node.op}({ast_to_infix(node.arg)})"
    return repr(node)


with st.sidebar:
    st.markdown("### 🌳 CalcTree Lab")
    st.caption("Đề tài 33 · AST & Đạo hàm ký hiệu")
    x_val = st.number_input("Giá trị x", value=1.50, step=0.10, format="%.2f")
    order = st.selectbox("Kiểu duyệt", ["preorder", "inorder", "postorder"], index=0)
    deriv_order = st.number_input("Đạo hàm cấp k", min_value=0, max_value=5, value=2, step=1)
    simplify_on = st.toggle("Rút gọn biểu thức", value=True)
    st.divider()
    st.caption("Biểu thức mẫu")
    presets = [
        ("Đa thức & sin", "(x^2 + 1) * sin(x)"),
        ("Bậc 3", "x^3 - 4*x^2 + 7*x - 2"),
        ("Cos", "cos(x^2) + 2*x"),
    ]
    for label, expr in presets:
        if st.button(label, width="stretch"):
            st.session_state.expr_text = expr
            st.rerun()

st.markdown('<span class="badge">CALCTREE · SYMBOLIC AST</span>', unsafe_allow_html=True)
st.title("CalcTree — Máy tính biểu thức & Đạo hàm ký hiệu")

left, right = st.columns([7, 5], gap="large")
with left:
    st.text_input("Biểu thức trung tố", key="expr_text")
    run_btn = st.button("Phân tích & Tính toán", type="primary", width="stretch")
with right:
    st.markdown("#### Quy tắc tham chiếu")
    st.latex(r"(u \cdot v)' = u'v + uv',\quad (f(g(x)))' = f'(g(x))\cdot g'(x)")

if run_btn:
    try:
        if parse_expr is None or eval_expr is None or traverse is None or diff_expr is None:
            raise RuntimeError("Không tìm thấy đủ hàm parse_expr / eval_expr / traverse / diff_expr trong core/.")

        raw = parse_expr(st.session_state.expr_text)
        tree = simplify_expr(raw) if simplify_on else raw
        env = {"x": float(x_val)}
        val = eval_expr(tree, env)

        derivs = []
        cur = tree
        for k in range(1, int(deriv_order) + 1):
            cur = diff_expr(cur, "x")
            if simplify_on:
                cur = simplify_expr(cur)
            try:
                d_val = eval_expr(cur, env)
            except Exception:
                d_val = None
            derivs.append((k, cur, d_val))

        k_target = int(deriv_order)
        target_tree = tree if k_target == 0 else derivs[-1][1]
        target_val = val if k_target == 0 else derivs[-1][2]

        st.divider()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric(f"f({x_val:g})", f"{val:g}")
        c2.metric(f"f^({k_target})({x_val:g})", f"{target_val:g}" if target_val is not None else "N/A")
        c3.metric("Số nút AST", count_nodes(tree))
        c4.metric("Độ sâu cây", tree_depth(tree))

        t1, t2, t3, t4 = st.tabs(["Tổng quan", "Đạo hàm từng cấp", "Sơ đồ AST", "JSON"])
        with t1:
            st.markdown("**Biểu thức hiển thị:** `" + ast_to_infix(tree) + "`")
            for o in ["preorder", "inorder", "postorder"]:
                seq = traverse(tree, o)
                st.write(f"**{o}:**", " ".join(str(x) for x in seq))
            with st.expander("Chi tiết AST (repr)"):
                st.code(repr(target_tree), language="python")
        with t2:
            if not derivs:
                st.info("Đang chọn cấp 0 (biểu thức gốc).")
            for k, dt, dv in derivs:
                label = f"Cấp {k} — giá trị tại x={x_val:g}: {dv if dv is not None else 'N/A'}"
                with st.expander(label, expanded=(k == k_target)):
                    st.write("**Dạng rút gọn/infix:**", ast_to_infix(dt))
                    st.code(repr(dt), language="python")
        with t3:
            st.graphviz_chart(build_graphviz(target_tree), width="stretch")
        with t4:
            payload = {
                "expr": st.session_state.expr_text,
                "x": float(x_val),
                "value": float(val),
                "deriv_order": k_target,
                "deriv_value": float(target_val) if target_val is not None else None,
                "infix": ast_to_infix(target_tree),
                "ast_repr": repr(target_tree),
            }
            json_str = json.dumps(payload, ensure_ascii=False, indent=2)
            st.code(json_str, language="json")
            st.download_button(
                "Tải báo cáo JSON",
                json_str.encode("utf-8"),
                file_name="calctree_report.json",
                mime="application/json",
            )
    except (ParseError, ValueError, ZeroDivisionError, KeyError, TypeError, RuntimeError) as exc:
        st.error(f"Lỗi: {exc}")st.markdown(
    """
    <style>
    section[data-testid="stSidebar"] div.stButton > button,
    section[data-testid="stSidebar"] button[kind="secondary"],
    section[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {
        background: #1E293B !important;
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        border: 1px solid #64748B !important;
        opacity: 1 !important;
    }
    section[data-testid="stSidebar"] div.stButton > button *,
    section[data-testid="stSidebar"] button[kind="secondary"] *,
    section[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] * {
        color: #F8FAFC !important;
        -webkit-text-fill-color: #F8FAFC !important;
        opacity: 1 !important;
    }
    section[data-testid="stSidebar"] div.stButton > button:hover {
        background: #0F766E !important;
        background-color: #0F766E !important;
        border-color: #2DD4BF !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
