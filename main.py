import matplotlib.pyplot as plt
import numpy as np

# 한글 폰트 깨짐 방지 설정 (환경에 따라 필요시 주석 해제)
# plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False


def simulate_scissor_arch(L=10.0, ratio=0.6, theta_deg=60, num_units=12):
  """
    편심 피벗(ratio = a / L)을 가진 시저스 구조의 전개 좌표 계산
    L: 막대 전체 길이
    ratio: 피벗 위치 비율 (0.5면 정중앙 -> 직선 전개, 0.5 초과 -> 아치 형성)
    theta_deg: 링크 간 전개 각도 (도)
    """
  a = L * ratio
  b = L * (1 - ratio)
  theta = np.radians(theta_deg)

  # 물리적 한계 각도 검증 (부재 간섭 방지 조건)
  if theta_deg < 15 or theta_deg > 165:
    print(
        f'경고: 전개 각도 {theta_deg}°는 물리적 간섭이 발생할 수 있는 범위입니다.'
    )

  # 한 단위체가 이루는 중심각 변화량 (기하학적 유도식 적용)
  # 두 이등변삼각형의 밑변 길이 차이로 인한 회전각 계산
  chord_a = 2 * a * np.sin(theta / 2)
  chord_b = 2 * b * np.sin(theta / 2)
  height = (L / 2) * np.cos(theta / 2)

  # 인접 단위체 간 회전각 (delta_phi)
  delta_phi = 2 * np.arctan((chord_a - chord_b) / (2 * height))

  # 시작점 초기화
  x_upper, y_upper = [0.0], [height]
  x_lower, y_lower = [0.0], [0.0]

  current_angle = 0.0
  for i in range(num_units):
    # 현재 단위체의 평균 진행 폭
    step_len = (chord_a + chord_b) / 2

    # 다음 절점 좌표 계산 (회전 변환 행렬 원리 적용)
    next_x_low = x_lower[-1] + chord_b * np.cos(current_angle)
    next_y_low = y_lower[-1] + chord_b * np.sin(current_angle)

    next_x_up = x_upper[-1] + chord_a * np.cos(current_angle)
    next_y_up = y_upper[-1] + chord_a * np.sin(current_angle)

    x_lower.append(next_x_low)
    y_lower.append(next_y_low)
    x_upper.append(next_x_up)
    y_upper.append(next_y_up)

    # 아치 곡률 형성을 위한 각도 누적 감소
    current_angle -= delta_phi

  return (x_upper, y_upper), (x_lower, y_lower)


# 그래프 시각화
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

# 1. 편심 비율에 따른 아치 전개 형태 비교
ratios = [0.50, 0.55, 0.62]
colors = ['gray', 'royalblue', 'crimson']
labels = [
    'Ratio 0.50 (Central Pivot - Flat)',
    'Ratio 0.55 (Low Arch)',
    'Ratio 0.62 (High Arch)',
]

for r, c, lbl in zip(ratios, colors, labels):
  (xu, yu), (xl, yl) = simulate_scissor_arch(
      L=10.0, ratio=r, theta_deg=70, num_units=14
  )
  ax1.plot(xu, yu, color=c, marker='o', markersize=3, label=lbl)
  ax1.plot(xl, yl, color=c, marker='o', markersize=3)
  # X자 가위 링크 연결선 그리기
  for i in range(len(xu) - 1):
    ax1.plot([xu[i], xl[i + 1]], [yu[i], yl[i + 1]], color=c, alpha=0.4)
    ax1.plot([xl[i], xu[i + 1]], [yl[i], yu[i + 1]], color=c, alpha=0.4)

ax1.set_title('Deployable Scissor Arch Geometry by Pivot Ratio')
ax1.set_xlabel('Span (m)')
ax1.set_ylabel('Height (m)')
ax1.axis('equal')
ax1.grid(True, linestyle='--', alpha=0.5)
ax1.legend()

# 2. 전개 각도 변화에 따른 아치 최대 높이 및 스팬(폭) 변화 분석
angles = np.linspace(20, 150, 30)
spans, max_heights = [], []

for ang in angles:
  (xu, yu), (xl, yl) = simulate_scissor_arch(
      L=10.0, ratio=0.58, theta_deg=ang, num_units=14
  )
  spans.append(max(xl) - min(xl))
  max_heights.append(max(yu))

ax2.plot(angles, spans, label='Total Span (Width)', color='teal', linewidth=2)
ax2.plot(
    angles, max_heights, label='Max Arch Height', color='darkorange', linewidth=2
)
ax2.set_title('Span & Height vs. Deployment Angle (Ratio=0.58)')
ax2.set_xlabel('Deployment Angle (deg)')
ax2.set_ylabel('Dimension (m)')
ax2.grid(True, linestyle='--', alpha=0.5)
ax2.legend()

plt.tight_layout()
plt.show()
