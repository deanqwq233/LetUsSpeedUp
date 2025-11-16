import turtle as t
import math

def Init_Parameters():
    global B, U, m, q, Rmax, π, n, x, y, θ, α, Revolve_direction, v, v1, r, Ek, k, K, SCALE, SCREEN_W, SCREEN_H
    B = eval(input("B /T = "))        # 磁感应强度
    U = eval(input("U /V = "))        # 加速电压（两个电场相同）
    m = eval(input("m /kg = "))       # 质量
    q = eval(input("q /C = "))        # 电荷量
    Rmax = eval(input("Rmax /m = "))  # D形盒半径

    π = math.pi
    n = 1                             # 粒子被加速的次数
    x = float()                       # 粒子实际位置横坐标
    y = float()                       # 粒子实际位置纵坐标
    θ = int()                         # 轨迹圆心角
    α = int()                         # 碰触边界瞬间的圆心角
    Ek = float()                      # 粒子动能
    Revolve_direction = int()         # 旋转方向

    v = v1 = (2 * abs(q) * U / m) ** (1/2)  # 第一次加速后的速度
    r = abs(m * v / (q * B))                # 轨迹半径
    k = ((n + 2) / n) ** 0.5                # 修改：每圈加速4次，所以每次加速后速度比为√((n+2)/n)
    SCALE = 2                                # 坐标放大系数（例如 2）
    # 读取屏幕分辨率，计算能让整个加速器最大化显示的缩放系数
    try:
        import tkinter as _tk
        _root = _tk.Tk()
        SCREEN_W = _root.winfo_screenwidth()
        SCREEN_H = _root.winfo_screenheight()
        _root.destroy()
    except Exception:
        # 如果无法获取屏幕分辨率，回退到默认值（保证程序仍能运行）
        SCREEN_W = 1000
        SCREEN_H = 1000

    # 给一点边缘留白，让窗口上的控件/任务栏不遮挡绘图
    PAD = 0.92

    # 计算基于屏幕的最大 K，使得半径 K * Rmax 不超过屏幕半宽或半高的 PAD 比例
    K_screen = min((SCREEN_W * PAD / 2) / Rmax, (SCREEN_H * PAD / 2) / Rmax)

    # 保留原先的经验系数作为期望值（可通过 SCALE 放大），但不能超过屏幕允许的 K
    K_desired = 400 / Rmax * SCALE
    K = min(K_desired, K_screen)

def Set_Screen():
    screen = t.Screen()
    screen.title("双电场回旋加速器 - 每圈加速4次")
    screen.bgcolor("white")
    # 关闭自动刷新，改为在关键时刻手动更新，减少界面负载
    t.tracer(0, 0)

def Set_Turtle():
    global crevice_x, crevice_y, boundary, annotate_Rmax, magnetic_lines, annotate_v1, annotate_v, particle
    # 使用之前读取到的屏幕分辨率，设置窗口为接近全屏但保留少量边距
    try:
        w = int(SCREEN_W * 0.98)
        h = int(SCREEN_H * 0.96)
        t.setup(width=w, height=h)
    except Exception:
        # 回退到相对全屏模式
        t.setup(width=1.0, height=1.0)
    t.speed(0)

    # 创建两个加速电场的画笔
    crevice_x = t.Turtle()    # x轴方向的加速电场
    crevice_y = t.Turtle()    # y轴方向的加速电场
    boundary = t.Turtle()     # D形盒边界
    annotate_Rmax = t.Turtle()
    magnetic_lines = t.Turtle()
    annotate_v1 = t.Turtle()
    annotate_v = t.Turtle()
    particle = t.Turtle()     # 粒子轨迹

    crevice_x.speed(0)
    crevice_y.speed(0)
    boundary.speed(0)
    annotate_Rmax.speed(0)
    magnetic_lines.speed(0)
    annotate_v1.speed(0)
    annotate_v.speed(0)
    particle.speed(0)

    crevice_x.color("red")
    crevice_y.color("blue")
    boundary.color("green")
    annotate_Rmax.color("grey")
    annotate_v1.color("red")
    annotate_v.color("orange")

    crevice_x.width(3)
    crevice_y.width(3)
    annotate_Rmax.width(5)
    annotate_v1.width(5)
    annotate_v.width(5)
    particle.width(1)

    crevice_x.ht()
    crevice_y.ht()
    boundary.ht()
    annotate_Rmax.ht()
    magnetic_lines.ht()
    annotate_v1.ht()
    annotate_v.ht()

def Crevice():
    # 绘制x轴方向的加速电场（水平）
    crevice_x.pu()
    crevice_x.goto(-K * Rmax, K * 1)
    crevice_x.pd()
    crevice_x.fd(2 * K * Rmax)
    crevice_x.pu()
    crevice_x.goto(-K * Rmax, -K * 1)
    crevice_x.pd()
    crevice_x.fd(2 * K * Rmax)
    
    # 绘制y轴方向的加速电场（垂直）
    crevice_y.pu()
    crevice_y.goto(K * 1, -K * Rmax)
    crevice_y.pd()
    crevice_y.seth(90)
    crevice_y.fd(2 * K * Rmax)
    crevice_y.pu()
    crevice_y.goto(-K * 1, -K * Rmax)
    crevice_y.pd()
    crevice_y.fd(2 * K * Rmax)

def Boundary():
    boundary.pu()
    boundary.goto(0, -K * Rmax)
    boundary.pd()
    boundary.circle(K * Rmax)

def Annotate_Rmax():
    annotate_Rmax.seth(45)
    annotate_Rmax.pu()
    annotate_Rmax.goto(math.cos(π/4) * K * Rmax, math.sin(π/4) * K * Rmax)
    annotate_Rmax.write("Rₘ={}m".format(Rmax), font=("Arial", 20, "normal"))
    annotate_Rmax.rt(150)
    annotate_Rmax.fd(20)
    annotate_Rmax.bk(20)
    annotate_Rmax.rt(60)
    annotate_Rmax.fd(20)

def Magnetic_Lines():
    magnetic_lines.pu()
    magnetic_lines.goto(-350 * SCALE, 300 * SCALE)
    magnetic_lines.write("B={}T".format(B), font=("Arial", int(30 * SCALE), "normal"))

    magnetic_field = '✕' if B > 0 else '●'

    for i in range(-400, 401, 100):
        for j in range(-400, 401, 100):
            magnetic_lines.goto(i * SCALE, j * SCALE)
            magnetic_lines.write(magnetic_field, font=("Arial", int(15 * SCALE), "normal"))

def Annotate_v1():
    annotate_v1.seth(90)
    annotate_v1.pu()
    annotate_v1.goto(50 * SCALE, 50 * SCALE)
    annotate_v1.pd()
    annotate_v1.write("v₁={:.2f}m/s".format(v), font=("Arial", 16, "normal"))

def Track_Parameters():
    global center_x, center_y, orient_center, Revolve_direction
    center_x = float()
    center_y = float()
    orient_center = int()

    if q * B > 0:
        Revolve_direction = 1
        center_x = -r
        center_y = 0
        orient_center = 1
    elif q * B < 0:
        Revolve_direction = -1
        center_x = r
        center_y = 0
        orient_center = -1

def Revolve(center_x, center_y, θ, Revolve_direction):
    global x, y, r
    x = Revolve_direction * r * math.cos(θ * π / 180) + center_x
    y = r * math.sin(θ * π / 180) + center_y
    X = K * x
    Y = K * y
    try:
        particle.goto(X, Y)
    except Exception as e:
        # 画布已被关闭或不可用，抛出以便上层优雅退出
        raise RuntimeError("canvas_unavailable") from e

def Particle():
    global x, y, r, α, n, k, v, Ek, center_x, center_y, orient_center
    
    particle.pu()
    particle.goto(K * x, K * y)
    particle.pd()
    particle.shapesize(0.2)
    particle.shape("circle")
    
    # 使用动能逐步增加的方式：每次加速加上 |q|*U
    Break = False

    # 初始化动能（第一次已经加速过一次，v 已为 v1）
    Ek = 0.5 * m * v**2

    # 当粒子穿过画布上画的裂缝线 (x=±1 或 y=±1) 时发生加速
    crevice_tol = 0.1  # 当粒子在裂缝线附近（米）时触发加速（设小一些更精确）
    in_crevice = False

    # 非相对论的角频率（幅值）: ω = |q|*|B|/m
    omega = abs(q * B / m)

    # 选择角度步长（弧度），以及对应的时间步长 dt，使数值步进类似以前的视觉分辨率
    dtheta = math.radians(0.5)  # 每步角位移（0.5度），更细可以减少越界和位置误差
    # 防止 omega 为 0
    if omega == 0:
        dt = 1e-3
    else:
        dt = dtheta / omega

    # 初始角度（弧度），从 (x,y) = (0,0) 时对应 theta=0
    theta = 0.0

    # 用上一步位置用于边界精确求交
    x_prev, y_prev = x, y
    theta_prev = 0.0
    while not Break:
        # 每个时间步更新角度（符号由 Revolve_direction 决定）
        theta_prev = theta
        x_prev, y_prev = x, y
        theta += Revolve_direction * omega * dt

        # 更新粒子位置（以当前 r 与圆心）
        x = Revolve_direction * r * math.cos(theta) + center_x
        y = r * math.sin(theta) + center_y

        # 检查是否到达边界（超出盒子半径），若跨步越界则求解线性插值找到精确交点
        if x**2 + y**2 >= Rmax**2:
            # 线性参数化 P(t) = P_prev + t*(P - P_prev), 求 |P(t)| = Rmax
            dx = x - x_prev
            dy = y - y_prev
            a = dx*dx + dy*dy
            b = 2*(x_prev*dx + y_prev*dy)
            c = x_prev*x_prev + y_prev*y_prev - Rmax*Rmax
            t_hit = None
            if abs(a) < 1e-12:
                t_hit = 0.0
            else:
                disc = b*b - 4*a*c
                if disc < 0:
                    t_hit = 0.0
                else:
                    sqrt_disc = math.sqrt(disc)
                    t1 = (-b + sqrt_disc) / (2*a)
                    t2 = (-b - sqrt_disc) / (2*a)
                    # 选择在 (0,1] 区间内的解
                    candidates = [t for t in (t1, t2) if 0.0 <= t <= 1.0]
                    t_hit = min(candidates) if candidates else max(min(t1, t2), 0.0)

            # 插值到精确边界点
            x = x_prev + t_hit * dx
            y = y_prev + t_hit * dy
            # 插值角度
            theta = theta_prev + t_hit * (theta - theta_prev)
            α = int(math.degrees(theta) % 360)
            print(f"触界(修正): P=( {x:.4f} , {y:.4f} ) , 圆心=( {center_x:.4f} , {center_y:.4f} ), α={α}")
            Break = True
            break

        # 判断是否处于任一裂缝附近（水平裂缝在 y=±1，垂直裂缝在 x=±1）
        near_horiz = abs(abs(y) - 1) < crevice_tol
        near_vert = abs(abs(x) - 1) < crevice_tol

        # 只有在刚离开裂缝并再次进入时才触发一次加速（防抖）
        if (near_horiz or near_vert) and not in_crevice:
            # 在触发加速前，先精确求出与裂缝 (x=±1 或 y=±1) 的交点，
            # 以消除因步长或容差导致的角度偏差。
            dx = x - x_prev
            dy = y - y_prev
            t_cross = None
            if near_vert:
                tx = math.copysign(1.0, x)
                if abs(dx) > 1e-12:
                    t_temp = (tx - x_prev) / dx
                    if 0.0 <= t_temp <= 1.0:
                        t_cross = t_temp
            elif near_horiz:
                ty = math.copysign(1.0, y)
                if abs(dy) > 1e-12:
                    t_temp = (ty - y_prev) / dy
                    if 0.0 <= t_temp <= 1.0:
                        t_cross = t_temp

            if t_cross is not None:
                # 插值到精确裂缝点（同时修正角度 theta）
                x = x_prev + t_cross * dx
                y = y_prev + t_cross * dy
                theta = theta_prev + t_cross * (theta - theta_prev)

            old_r = r

            # 动能增加一个电压阶跃（绝对值）
            Ek += abs(q) * U

            # 从动能计算新速度和半径
            v = (2 * Ek / m) ** 0.5
            r = abs(m * v / (q * B))

            # 计算从粒子位置到旧圆心的单位向量（以当前 theta 为参考）
            θ_rad = theta
            npx = -Revolve_direction * math.cos(θ_rad)
            npy = -math.sin(θ_rad)

            # 圆心沿该单位向量平移 (r_new - r_old)
            delta = r - old_r
            old_center_x, old_center_y = center_x, center_y
            center_x += delta * npx
            center_y += delta * npy

            n += 1

            # 在画布上标记加速事件并画出圆心移动（用于调试可视化）
            particle.dot(6, "red" if near_vert else "blue")
            boundary.pu()
            boundary.color("purple")
            boundary.width(2)
            boundary.goto(K * old_center_x, K * old_center_y)
            boundary.pd()
            boundary.goto(K * center_x, K * center_y)
            boundary.pu()

            # 诊断：高精度输出角度 / 由位置反算角度 / 与理想裂缝交点的理论角度比较
            theta_deg = math.degrees(theta)
            # 从当前位置根据几何关系反算出的角度（用 atan2(sin, cos)）
            if r != 0:
                theta_from_pos_deg = math.degrees(math.atan2((y - center_y), (Revolve_direction * (x - center_x))))
            else:
                theta_from_pos_deg = 0.0

            def _norm_deg(d):
                return ((d + 180.0) % 360.0) - 180.0

            delta_pos = _norm_deg(theta_deg - theta_from_pos_deg)

            # 计算理想裂缝交点对应的理论角度（考虑象限）
            expected_theta = None
            if near_vert:
                tx = math.copysign(1.0, x)
                # cos(theta)_expected = (tx - center_x) / (Revolve_direction * r)
                if r != 0:
                    cos_val = (tx - center_x) / (Revolve_direction * r)
                    cos_val = max(-1.0, min(1.0, cos_val))
                    sin_val = math.copysign(math.sqrt(max(0.0, 1.0 - cos_val * cos_val)), (y - center_y))
                    expected_theta = math.degrees(math.atan2(sin_val, cos_val))
                else:
                    expected_theta = 0.0
            else:
                ty = math.copysign(1.0, y)
                if r != 0:
                    sin_val = (ty - center_y) / r
                    sin_val = max(-1.0, min(1.0, sin_val))
                    cos_val = math.copysign(math.sqrt(max(0.0, 1.0 - sin_val * sin_val)), Revolve_direction * (x - center_x))
                    expected_theta = math.degrees(math.atan2(sin_val, cos_val))
                else:
                    expected_theta = 0.0

            delta_expected = _norm_deg(theta_deg - expected_theta) if expected_theta is not None else 0.0

            print(f"第{n}次加速: θ={theta_deg:.6f}°, θ_from_pos={theta_from_pos_deg:.6f}°, Δ_pos={delta_pos:.6f}° ({'vert' if near_vert else 'horiz'}) v={v:.2f}m/s r={r:.2f}m Δr={delta:.4f}m")
            print(f"    粒子位置 P=( {x:.4f} , {y:.4f} ) m")
            print(f"    圆心 old=( {old_center_x:.4f} , {old_center_y:.4f} ) -> new=( {center_x:.4f} , {center_y:.4f} ) m")
            print(f"    expected θ={expected_theta:.6f}°, Δ_expected={delta_expected:.6f}°")

            # 设置标志，直到粒子离开裂缝范围前都不再触发
            in_crevice = True

            # 刷新屏幕以便看到标记
            t.update()

        # 重置 in_crevice，当粒子远离所有裂缝时允许下一次触发
        if not (near_horiz or near_vert):
            in_crevice = False

        # 绘制粒子位置
        try:
            particle.goto(K * x, K * y)
        except Exception as e:
            raise RuntimeError("canvas_unavailable") from e

def Annotate_v():
    annotate_v.pu()
    annotate_v.goto(K * x, K * y)
    annotate_v.pd()

    # 以角度为单位设置方向：速度切线方向
    if Revolve_direction == -1:
        heading = 90 - α
    else:
        heading = α + 90
    annotate_v.seth(heading)
    
    annotate_v.fd(30 * SCALE * v / v1)
    
    # 绘制箭头
    annotate_v.rt(150)
    annotate_v.begin_fill()
    for i in range(3):
        annotate_v.fd(8 * SCALE)
        annotate_v.rt(120)
    annotate_v.end_fill()

    annotate_v.lt(150)
    annotate_v.pu()
    annotate_v.fd(50)
    annotate_v.pd()
    annotate_v.write("v={:.2f}m/s".format(v), font=("Arial", 16, "normal"))

    print("\n最终结果:")
    print("v = {:.2e} m/s".format(v))
    print("Eₖ = {:.2e} J".format(Ek))
    print("总加速次数: {}".format(n-1))

def main():
    Init_Parameters()
    Set_Screen()
    Set_Turtle()
    Crevice()
    Boundary()
    Annotate_Rmax()
    Magnetic_Lines()
    Annotate_v1()
    Track_Parameters()
    Particle()
    Annotate_v()
    t.done()

if __name__ == "__main__":
    main()