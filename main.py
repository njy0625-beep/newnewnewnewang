import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

st.set_page_config(
    page_title="가변형 시저스 구조 시뮬레이터", layout="wide"
)
st.title("가변형·전개형 건축 구조(시저스 아치) 기하학 시뮬레이션")

# 사이드바에서 변수 실시간 조절 (발표 시 시연용)
st.sidebar.header("구조 변수 설정")
ratio = st.sidebar.slider("피벗 편심 비율 (a / L)", 0.50, 0.65, 0.58, 0.01)
theta_deg = st.sidebar.slider("전개 각도 (도)", 20, 150, 70, 5)
num_units = st.sidebar.slider("링크 단위 개수", 6, 20, 14, 1)


def simulate_scissor_arch(
    L=10.0, ratio=0.58, theta_deg=70, num_units=14
):
  a = L * ratio
  b = L * (1 - ratio)
  theta = np.radians(theta_deg)

  chord_a = 2 * a * np.sin(theta / 2)
  chord_b = 2 * b * np.sin(theta / 2)
  height = (L / 2) * np.cos(theta / 2)

  delta_phi = 2 * np.arctan((chord_a - chord_b) / (2 * height))

  x_upper, y_upper = [0.0], [height]
  x_lower, y_lower = [0.0], [0.0]

  current_angle = 0.0
  for _ in range(num_units):
    x_lower.append(x_lower[-1] + chord_b * np.cos(current_angle))
    y_lower.append(y_lower[-1] + chord_b * np.sin(current_angle))
    x_upper.append(x_upper[-1] + chord_a * np.cos(current_angle))
    y_upper.append(y_upper[-1] + chord_a * np.sin(current_angle))
    current_angle -= delta_phi

  return (x_upper, y_upper), (x_lower, y_lower)


fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

# 1. 실시간 아치 형태
(xu, yu), (xl, yl) = simulate_scissor_arch(
    10.0, ratio, theta_deg, num_units
)
ax1.plot(
    xu, yu, color="crimson", marker="o", markersize=4, label="Upper Nodes"
)
ax1.plot(
    xl, yl, color="royalblue", marker="o", markersize=4, label="Lower Nodes"
)
for i in range(len(xu) - 1):
  ax1.plot([xu[i], xl[i + 1]], [yu[i], yl[i + 1]], color="gray", alpha=0.5)
  ax1.plot([xl[i], xu[i + 1]], [yl[i], yu[i + 1]], color="gray", alpha=0.5)

ax1.set_title(
    f"Scissor Arch Shape (Ratio={ratio}, Angle={theta_deg} deg)"
)
ax1.set_xlabel("Span (m)")
ax1.set_ylabel("Height (m)")
ax1.axis("equal")
ax1.grid(True, linestyle="--", alpha=0.5)
ax1.legend()

# 2. 전개 각도에 따른 폭과 높이 변화
angles = np.linspace(20, 150, 30)
spans, max_heights = [], []
for ang in angles:
  (xu_a, yu_a), (xl_a, yl_a) = simulate_scissor_arch(
      10.0, ratio, ang, num_units
  )
  spans.append(max(xl_a) - min(xl_a))
  max_heights.append(max(yu_a))

ax2.plot(
    angles, spans, label="Total Span (Width)", color="teal", linewidth=2
)
ax2.plot(
    angles,
    max_heights,
    label="Max Arch Height",
    color="darkorange",
    linewidth=2,
)
ax2.set_title("Span & Height vs. Deployment Angle")
ax2.set_xlabel("Deployment Angle (deg)")
ax2.set_ylabel("Dimension (m)")
ax2.grid(True, linestyle="--", alpha=0.5)
ax2.legend()

plt.tight_layout()

# Streamlit 화면에 그래프 출력 (plt.show() 대신 사용)
st.pyplot(fig)
