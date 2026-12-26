from __future__ import annotations

import streamlit as st

from core.ast import diff_expr, eval_expr, traverse
from core.parser import ParseError, parse_expr

st.set_page_config(page_title="CalcTree — Đề tài 33", layout="wide")
st.title("CalcTree — Máy tính biểu thức & Đạo hàm ký hiệu")

expr_text = st.text_input("Biểu thức trung tố", value="(x^2 + 1) * sin(x)")
col1, col2, col3 = st.columns(3)
x_val = col1.number_input("Giá trị x", value=1.5, step=0.1)
order = col2.selectbox("Kiểu duyệt", ["preorder", "inorder", "postorder"])
deriv_order = col3.number_input("Đạo hàm cấp k", min_value=0, max_value=4, value=1)

if st.button("Tính toán"):
    try:
        tree = parse_expr(expr_text)
        val = eval_expr(tree, {"x": float(x_val)})
        st.success(f"f({x_val:g}) = {val:g}")

        st.write("**Duyệt cây:**", " ".join(traverse(tree, order)))

        cur = tree
        for _ in range(int(deriv_order)):
            cur = diff_expr(cur, "x")
        d_val = eval_expr(cur, {"x": float(x_val)})
        st.info(f"Đạo hàm cấp {int(deriv_order)} tại x={x_val:g}: {d_val:g}")
        st.code(repr(cur), language="python")
    except (ParseError, ValueError, ZeroDivisionError, KeyError) as exc:
        st.error(f"Lỗi: {exc}")