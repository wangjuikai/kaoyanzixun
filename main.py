import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.animation import FuncAnimation


def create_pokeball():
    """
    使用 Matplotlib 绘制一个带有自转和呼吸灯动画的 3D 精灵球
    """
    # 1. 设置画布
    fig = plt.figure(figsize=(8, 8), facecolor='#202023')
    ax = fig.add_subplot(111, projection='3d')
    ax.set_facecolor('#202023')

    # 2. 生成球体数据 (网格)
    u = np.linspace(0, 2 * np.pi, 100)
    v = np.linspace(0, np.pi, 100)
    u, v = np.meshgrid(u, v)

    r = 5.0
    x = r * np.sin(v) * np.cos(u)
    y = r * np.sin(v) * np.sin(u)
    z = r * np.cos(v)

    # 3. 计算颜色映射
    colors = np.empty(x.shape, dtype=object)
    band_width = 0.4

    colors[z >= band_width / 2] = '#e60012'  # 红
    colors[z <= -band_width / 2] = '#f0f0f0'  # 白
    colors[(z > -band_width / 2) & (z < band_width / 2)] = '#1a1a1a'  # 黑

    # 4. 绘制球体表面
    ax.plot_surface(x, y, z, facecolors=colors,
                    rstride=1, cstride=1,
                    shade=True, antialiased=False)

    # 5. 绘制按钮部分
    button_r = r + 0.2

    # 黑色外圈 (静态)
    ax.scatter([button_r], [0], [0], color='#1a1a1a', s=1500, depthshade=False, marker='o')

    # 白色核心 (静态)
    ax.scatter([button_r + 0.1], [0], [0], color='white', s=600, depthshade=False, marker='o')

    # 呼吸灯光晕 (动态) - 我们保存这个对象以便在 update 中修改
    # 初始颜色设为红色，透明度 0
    glow = ax.scatter([button_r + 0.15], [0], [0], c='red', s=300, alpha=0.5, depthshade=False)

    # 6. 调整外观
    ax.set_box_aspect([1, 1, 1])
    ax.axis('off')

    # 7. 定义动画更新函数
    def update(frame):
        # -- 自转效果 --
        # 改变视角方位角 (azim)
        # frame 本身作为角度，每一帧转动一点
        ax.view_init(elev=10, azim=frame)

        # -- 呼吸灯效果 --
        # 使用正弦波生成 0.2 到 0.8 之间的透明度
        # frame * 5 让呼吸频率比旋转频率快一些
        alpha = (np.sin(np.radians(frame * 4)) + 1) / 2 * 0.6 + 0.2

        # 更新颜色: 红色 (R=1, G=0.2, B=0.2) + 动态 Alpha
        # set_color 接受 RGBA 元组
        glow.set_color((1.0, 0.2, 0.2, alpha))

        return glow,

    # 8. 创建并启动动画
    # frames: 生成 0 到 360 的角度序列
    # interval: 帧间隔 50ms (约 20fps)
    ani = FuncAnimation(fig, update, frames=np.arange(0, 360, 2), interval=50, blit=False)

    plt.title("Animated Poké Ball", color='white', fontsize=16, pad=20)
    print("动画渲染中... 请查看弹出的窗口。")
    plt.show()


if __name__ == "__main__":
    create_pokeball()