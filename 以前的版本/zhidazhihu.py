import numpy as np
import matplotlib
# 尝试设置一个常用的 GUI 后端以避免在无 GUI 后端下 plt.show() 立即返回
try:
    matplotlib.use('TkAgg')
except Exception:
    try:
        matplotlib.use('Qt5Agg')
    except Exception:
        # 如果都不可用，保留默认后端（可能是非交互式）
        pass
import time
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
import matplotlib.animation as animation
from matplotlib.patches import Arc, Rectangle

# 物理常数
ELECTRON_CHARGE = 1.602176634e-19  # 电子电荷量 (C)
PROTON_MASS = 1.67262192369e-27    # 质子质量 (kg)
ELECTRON_MASS = 9.1093837015e-31   # 电子质量 (kg)

# 设置中文显示（使用更常见的 Windows 字体以减少找不到字体的警告）
plt.rcParams["font.family"] = ["Microsoft YaHei", "SimHei", "sans-serif"]
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 粒子种类及其属性 (质量kg, 电荷量C, 颜色)
PARTICLES = {
    '质子': (PROTON_MASS, ELECTRON_CHARGE, 'red'),
    '电子': (ELECTRON_MASS, -ELECTRON_CHARGE, 'blue'),
    'α粒子': (4 * PROTON_MASS, 2 * ELECTRON_CHARGE, 'green'),
    '氘核': (2 * PROTON_MASS, ELECTRON_CHARGE, 'purple')
}

class CyclotronSimulator:
    def __init__(self):
        """初始化回旋加速器模拟器"""
        # 初始参数
        self.particle_type = '质子'
        self.mass, self.charge, self.color = PARTICLES[self.particle_type]
        self.d_radius = 0.3  # D形盒半径 (m)，初始值30cm
        self.magnetic_field = 1.0  # 磁感应强度 (T)
        self.voltage = 5.0  # 电压 (V)
        self.separation = 0.01  # D形盒间距 (m)
        # 模拟控制参数
        self.time_step = 2e-10  # 时间步长 (s) — 更小以提高采样精度
        self.substeps = 60  # 每帧执行的物理子步数（可调），默认更平衡的值
        self.frame_interval = 20  # 帧间隔 (ms) — 更低以提高帧率
        self.trail_length = 20000  # 粒子轨迹最大点数

        # 电场模式（默认竖向）
        self.electric_mode = '竖向'

        # 粒子初始状态
        self.reset_particle()
        
        # 创建图形和轴
        self.fig, self.ax = plt.subplots(figsize=(10, 8))
        plt.subplots_adjust(left=0.25, bottom=0.4)
        
        # 设置坐标轴范围
        self.ax.set_xlim(-self.d_radius*1.2, self.d_radius*1.2)
        self.ax.set_ylim(-self.d_radius*1.2, self.d_radius*1.2)
        self.ax.set_aspect('equal')
        self.ax.set_title('回旋加速器模拟')
        self.ax.set_xlabel('x (m)')
        self.ax.set_ylabel('y (m)')
        self.ax.grid(True, linestyle='--', alpha=0.7)
        
        # 绘制D形盒
        self.draw_d_boxes()
        
        # 粒子轨迹线
        self.trajectory_line, = self.ax.plot([], [], color=self.color, linestyle='-', linewidth=1, alpha=0.7)
        
        # 粒子当前位置
        self.particle_point, = self.ax.plot([], [], 'o', color=self.color, markersize=5)
        # 电场/力可视化线（显示电场作用方向与大小）
        self.e_field_line, = self.ax.plot([], [], color='orange', linewidth=2, alpha=0.9)
        
        # 创建控制面板
        self.create_control_panel()
        
        # 动画控制
        self.animation = None
        self.running = False
        self.update_display()
        
    def reset_particle(self):
        """重置粒子状态"""
        self.position = np.array([self.separation/2 - 0.001, 0.0])  # 初始位置 (靠近缝隙)
        self.velocity = np.array([0.0, 1e5])   # 初始速度
        self.trajectory = [self.position.copy()]
        self.escape = False  # 粒子是否飞出加速器
        self.phase = 0  # 用于交变电场
        # 记录最近一次计算的力，用于可视化
        self.last_force = np.array([0.0, 0.0])
        
    def draw_d_boxes(self):
        """绘制D形盒"""
        # 清除之前的D形盒
        for patch in self.ax.patches:
            patch.remove()
            
        # 左D形盒区域 (半圆 + 矩形)
        left_rect = Rectangle((-self.d_radius - self.separation/2, -self.d_radius),
                             self.d_radius, 2*self.d_radius,
                             facecolor='lightgray', alpha=0.3)
        left_half_circle = Arc((-self.separation/2, 0), 
                              width=2*self.d_radius, height=2*self.d_radius,
                              theta1=90, theta2=270, linewidth=2, color='gray')
        
        # 右D形盒区域 (半圆 + 矩形)
        right_rect = Rectangle((self.separation/2, -self.d_radius),
                              self.d_radius, 2*self.d_radius,
                              facecolor='lightgray', alpha=0.3)
        right_half_circle = Arc((self.separation/2, 0), 
                               width=2*self.d_radius, height=2*self.d_radius,
                               theta1=270, theta2=90, linewidth=2, color='gray')
        
        # 添加到轴
        self.ax.add_patch(left_rect)
        self.ax.add_patch(left_half_circle)
        self.ax.add_patch(right_rect)
        self.ax.add_patch(right_half_circle)
        
    def create_control_panel(self):
        """创建控制面板"""
        # 在创建控件时临时关闭交互以避免初始化期间处理鼠标/事件导致冲突
        plt.ioff()
        # 重新组织控件布局，避免互相覆盖（按从上到下的顺序）
        # D形盒半径滑块
        ax_radius = plt.axes([0.25, 0.33, 0.65, 0.03])
        self.radius_slider = Slider(ax_radius, 'D形盒半径 (m)', 0.1, 0.5, valinit=self.d_radius)
        self.radius_slider.on_changed(self.update_radius)
        
        # 磁感应强度滑块
        ax_bfield = plt.axes([0.25, 0.25, 0.65, 0.03])
        self.bfield_slider = Slider(ax_bfield, '磁感应强度 (T)', 0, 100, valinit=self.magnetic_field)
        self.bfield_slider.on_changed(self.update_bfield)
        
        # 电压滑块
        ax_voltage = plt.axes([0.25, 0.2, 0.65, 0.03])
        self.voltage_slider = Slider(ax_voltage, '电压 (V)', 0, 10, valinit=self.voltage)
        self.voltage_slider.on_changed(self.update_voltage)
        
        # 粒子种类选择
        ax_particle = plt.axes([0.05, 0.55, 0.15, 0.35])
        # RadioButtons 需要可下标/可迭代的标签列表，使用 list(PARTICLES.keys())
        # 在某些后端上创建 widgets 时可能会出现鼠标抓取冲突，重试几次以缓解
        for _ in range(3):
            try:
                self.particle_radio = RadioButtons(ax_particle, list(PARTICLES.keys()))
                break
            except RuntimeError:
                time.sleep(0.05)
        else:
            self.particle_radio = RadioButtons(ax_particle, list(PARTICLES.keys()))
        self.particle_radio.on_clicked(self.update_particle)
        
        # 电场方向选择（竖向 / 横向 / 双向）
        ax_electric_mode = plt.axes([0.05, 0.35, 0.15, 0.15])
        for _ in range(3):
            try:
                self.electric_mode_radio = RadioButtons(ax_electric_mode, ['竖向', '横向', '双向'])
                break
            except RuntimeError:
                time.sleep(0.05)
        else:
            self.electric_mode_radio = RadioButtons(ax_electric_mode, ['竖向', '横向', '双向'])
        self.electric_mode_radio.on_clicked(self.update_electric_mode)
        
        # 开始/暂停按钮
        ax_start_stop = plt.axes([0.25, 0.06, 0.15, 0.04])
        self.start_stop_button = Button(ax_start_stop, '开始')
        self.start_stop_button.on_clicked(self.toggle_animation)
        
        # 重置按钮
        ax_reset = plt.axes([0.45, 0.06, 0.15, 0.04])
        self.reset_button = Button(ax_reset, '重置')
        self.reset_button.on_clicked(self.reset_simulation)
        
        # 信息显示
        self.info_text = self.ax.text(0.02, 0.98, '', transform=self.ax.transAxes, 
                                     verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        # 采样子步数滑块（用于控制每帧的物理步数）
        ax_substeps = plt.axes([0.25, 0.25, 0.65, 0.03])
        self.substeps_slider = Slider(ax_substeps, '采样子步数', 1, 500, valinit=self.substeps, valstep=1)
        self.substeps_slider.on_changed(self.update_substeps)
        
        # 轨迹长度滑块（点数），控制轨迹保留长度
        ax_trail = plt.axes([0.25, 0.21, 0.65, 0.03])
        self.trail_slider = Slider(ax_trail, '轨迹长度', 100, 200000, valinit=self.trail_length, valstep=100)
        self.trail_slider.on_changed(self.update_trail_length)

        # 帧间隔滑块（ms），允许用户在性能与流畅度间权衡
        ax_frameint = plt.axes([0.25, 0.17, 0.65, 0.03])
        self.frame_slider = Slider(ax_frameint, '帧间隔 (ms)', 5, 200, valinit=self.frame_interval)
        self.frame_slider.on_changed(self.update_frame_interval)

        # 不启用全局交互模式，保持阻塞的 show() 行为（不要调用 plt.ion()）
        # 给后端短暂停留以稳定 widget 的状态，减少鼠标抓取冲突
        try:
            self.fig.canvas.draw_idle()
            plt.pause(0.05)
        except Exception:
            pass
        
    def update_radius(self, val):
        """更新D形盒半径"""
        self.d_radius = val
        self.ax.set_xlim(-self.d_radius*1.2, self.d_radius*1.2)
        self.ax.set_ylim(-self.d_radius*1.2, self.d_radius*1.2)
        self.draw_d_boxes()
        if not self.running:
            self.update_display()
        
    def update_bfield(self, val):
        """更新磁感应强度"""
        self.magnetic_field = val
        
    def update_voltage(self, val):
        """更新电压"""
        self.voltage = val
        
    def update_particle(self, label):
        """更新粒子种类"""
        self.particle_type = label
        self.mass, self.charge, self.color = PARTICLES[label]
        self.trajectory_line.set_color(self.color)
        self.particle_point.set_color(self.color)
        if self.running:
            self.reset_particle()
        else:
            self.reset_particle()
            self.update_display()

    def update_electric_mode(self, label):
        """更新电场方向模式：'竖向' / '横向' / '双向'"""
        self.electric_mode = label
        # 切换模式时重置粒子以观察差异
        self.reset_particle()
        self.update_display()

    def update_substeps(self, val):
        """更新每帧的物理子步数（采样率）"""
        try:
            self.substeps = int(val)
        except Exception:
            self.substeps = max(1, int(round(val)))

    def update_trail_length(self, val):
        """更新轨迹长度上限（点数）"""
        try:
            self.trail_length = int(val)
        except Exception:
            self.trail_length = max(100, int(round(val)))

    def update_frame_interval(self, val):
        """更新帧间隔（ms）"""
        self.frame_interval = float(val)
        if self.animation is not None:
            try:
                # 更新动画事件源的间隔
                self.animation.event_source.interval = int(self.frame_interval)
            except Exception:
                pass
        
    def toggle_animation(self, event):
        """切换动画运行状态"""
        if self.running:
            self.animation.event_source.stop()
            self.start_stop_button.label.set_text('开始')
        else:
            if self.escape:  # 如果粒子已飞出，重置
                self.reset_particle()
            if self.animation is None:
                self.animation = animation.FuncAnimation(
                    self.fig, self.update_frame,
                    interval=int(self.frame_interval), blit=True,
                    cache_frame_data=False, save_count=1000
                )
            else:
                self.animation.event_source.start()
            self.start_stop_button.label.set_text('暂停')
        self.running = not self.running
        
    def reset_simulation(self, event):
        """重置模拟"""
        self.reset_particle()
        self.update_display()
        if self.running:
            self.animation.event_source.stop()
            self.animation = animation.FuncAnimation(
                self.fig, self.update_frame,
                interval=int(self.frame_interval), blit=True,
                cache_frame_data=False, save_count=1000
            )
        
    def calculate_force(self):
        """计算粒子所受的力"""
        # 洛伦兹力 F = q(v × B)
        # 将速度扩展为 3D 向量 (z = 0) 再计算叉乘，避免 numpy 在 2D 与 3D 交叉时出错
        v3 = np.array([self.velocity[0], self.velocity[1], 0.0])
        magnetic_force = self.charge * np.cross(v3, np.array([0.0, 0.0, self.magnetic_field]))[:2]
        
        # 电场力 F = qE
        electric_force = np.array([0.0, 0.0])
        
        # 检查粒子是否在缝隙中且未飞出
        x, y = self.position[0], self.position[1]
        if not self.escape:
            # 交变电场，与粒子回旋频率同步
            electric_field = (self.voltage / self.separation) * np.sin(self.phase)
            # 根据电场模式决定在哪个缝隙内施加电场
            if self.electric_mode == '竖向':
                if abs(x) < self.separation/2 and abs(y) < self.d_radius:
                    direction = -1 if x < 0 else 1
                    electric_force = self.charge * direction * np.array([electric_field, 0.0])
            elif self.electric_mode == '横向':
                if abs(y) < self.separation/2 and abs(x) < self.d_radius:
                    direction = -1 if y < 0 else 1
                    electric_force = self.charge * direction * np.array([0.0, electric_field])
            else:  # 双向：在任一缝隙内作用相应方向分量
                # 如果在竖向缝隙
                fx = 0.0
                fy = 0.0
                if abs(x) < self.separation/2 and abs(y) < self.d_radius:
                    dirx = -1 if x < 0 else 1
                    fx = dirx * electric_field
                if abs(y) < self.separation/2 and abs(x) < self.d_radius:
                    diry = -1 if y < 0 else 1
                    fy = diry * electric_field
                electric_force = self.charge * np.array([fx, fy])
        
        total = magnetic_force + electric_force
        # 记录最近受力，供显示使用
        try:
            self.last_force = total.copy()
        except Exception:
            self.last_force = np.array(total)
        return total
        
    def update_physics(self):
        """更新粒子物理状态"""
        if self.escape:
            return
            
        # 计算力
        force = self.calculate_force()
        
        # 计算加速度 (F = ma)
        acceleration = force / self.mass
        
        # 更新速度 (v = v0 + a*dt)
        self.velocity += acceleration * self.time_step
        
        # 更新位置 (x = x0 + v*dt)
        self.position += self.velocity * self.time_step
        
        # 检查粒子是否飞出D形盒
        if np.linalg.norm(self.position) > self.d_radius:
            self.escape = True
            
        # 添加当前位置到轨迹
        self.trajectory.append(self.position.copy())
        # 限制轨迹长度，防止内存问题（由滑块控制）
        if len(self.trajectory) > max(100, int(self.trail_length)):
            # 丢弃最早的点以保持最新轨迹
            excess = len(self.trajectory) - int(self.trail_length)
            if excess <= 0:
                excess = 1
            # 使用切片一次性移除以提高性能
            self.trajectory = self.trajectory[excess:]
            
    def update_display(self):
        """更新显示"""
        # 更新轨迹
        trajectory_array = np.array(self.trajectory) if self.trajectory else np.array([])
        if len(trajectory_array) > 0:
            self.trajectory_line.set_data(trajectory_array[:, 0], trajectory_array[:, 1])
        
        # 更新粒子位置（用长度为1的序列以满足 matplotlib 要求）
        self.particle_point.set_data([self.position[0]], [self.position[1]])
        
        # 更新信息文本
        speed = np.linalg.norm(self.velocity)
        # 动能 (J转换为eV)
        kinetic_energy = (0.5 * self.mass * speed**2) / ELECTRON_CHARGE
        # 轨迹半径 (根据当前速度计算)
        if self.magnetic_field > 0 and np.linalg.norm(self.velocity) > 0:
            radius = (self.mass * speed) / (abs(self.charge) * self.magnetic_field)
        else:
            radius = 0
            
        info = [f'粒子: {self.particle_type}',
                f'速度: {speed:.2e} m/s',
                f'动能: {kinetic_energy:.2e} eV',
                f'轨迹半径: {radius:.4f} m']
        
        if self.escape:
            info.append("\n粒子已飞出加速器!")
            
        self.info_text.set_text('\n'.join(info))
        # 更新电场/力显示线（根据最近一次受力绘制短向量）
        try:
            f = np.array(self.last_force)
            mag = np.linalg.norm(f)
            if mag > 0:
                # 缩放因子用于在图中可视化力方向（可根据需要微调）
                scale = 5e6  # 经验值：把力放大以便可视化
                fx, fy = f[0] * scale, f[1] * scale
                x0, y0 = self.position[0], self.position[1]
                self.e_field_line.set_data([x0, x0 + fx], [y0, y0 + fy])
                self.e_field_line.set_visible(True)
            else:
                self.e_field_line.set_data([], [])
                self.e_field_line.set_visible(False)
        except Exception:
            self.e_field_line.set_data([], [])
            self.e_field_line.set_visible(False)

        return self.trajectory_line, self.particle_point, self.info_text, self.e_field_line
        
    def update_frame(self, frame):
        """更新动画帧"""
        # 执行多个时间步以提高模拟精度；子步数由 self.substeps 控制
        for _ in range(max(1, int(self.substeps))):
            self.calculate_phase()
            self.update_physics()
            
        return self.update_display()
        
    def calculate_phase(self):
        """计算交变电场相位，使其与粒子回旋同步"""
        if self.magnetic_field == 0:
            self.phase = 0
            return
            
        # 计算回旋周期
        cyclotron_period = 2 * np.pi * self.mass / (abs(self.charge) * self.magnetic_field) if self.charge != 0 else 0
        if cyclotron_period == 0:
            self.phase = 0
            return
        # 每个物理子步更新相位，使电场频率与回旋频率同步（每次调用代表一个 time_step）
        self.phase += 2 * np.pi * (self.time_step) / cyclotron_period
        
    def show(self):
        """显示模拟界面"""
        # tight_layout 与包含 widget 的复杂布局可能产生警告，避免调用以减少噪音
        try:
            self.fig.canvas.draw_idle()
        except Exception:
            pass
        # 强制阻塞显示，避免某些后端或交互模式导致立即返回
        plt.show(block=True)

# 运行模拟
if __name__ == '__main__':
    simulator = CyclotronSimulator()
    simulator.show()