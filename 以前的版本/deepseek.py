import turtle as t
import math

def Init_Parameters():
    global B, U, m, q, Rmax, π, n, x, y, θ, α, Revolve_direction, v, v1, r, Ek, k, K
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
    K = 400 / Rmax                          # 缩放系数

def Set_Screen():
    screen = t.Screen()
    screen.title("双电场回旋加速器 - 每圈加速4次")
    screen.bgcolor("white")
    # 关闭自动刷新，改为在关键时刻手动更新，减少界面负载
    t.tracer(0, 0)

def Set_Turtle():
    global crevice_x, crevice_y, boundary, annotate_Rmax, magnetic_lines, annotate_v1, annotate_v, particle
    t.setup(1000, 1000, None, 0)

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
    crevice_x.goto(-K * Rmax, 1)
    crevice_x.pd()
    crevice_x.fd(2 * K * Rmax)
    crevice_x.pu()
    crevice_x.goto(-K * Rmax, -1)
    crevice_x.pd()
    crevice_x.fd(2 * K * Rmax)
    
    # 绘制y轴方向的加速电场（垂直）
    crevice_y.pu()
    crevice_y.goto(1, -K * Rmax)
    crevice_y.pd()
    crevice_y.seth(90)
    crevice_y.fd(2 * K * Rmax)
    crevice_y.pu()
    crevice_y.goto(-1, -K * Rmax)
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
    magnetic_lines.goto(-350, 300)
    magnetic_lines.write("B={}T".format(B), font=("Arial", 30, "normal"))

    magnetic_field = '✕' if B > 0 else '●'

    for i in range(-400, 401, 100):
        for j in range(-400, 401, 100):
            magnetic_lines.goto(i, j)
            magnetic_lines.write(magnetic_field, font=("Arial", 15, "normal"))

def Annotate_v1():
    annotate_v1.seth(90)
    annotate_v1.pu()
    annotate_v1.goto(50, 50)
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
    crevice_tol = 0.5  # 当粒子在裂缝线附近（米）时触发加速
    in_crevice = False

    while not Break:
        for θ in range(0, 361):
            # 检查是否到达边界
            if x**2 + y**2 >= Rmax**2:
                α = θ
                Break = True
                break

            # 判断是否处于任一裂缝附近（水平裂缝在 y=±1，垂直裂缝在 x=±1）
            near_horiz = abs(abs(y) - 1) < crevice_tol
            near_vert = abs(abs(x) - 1) < crevice_tol

            # 只有在刚离开裂缝并再次进入时才触发一次加速（防抖）
            if (near_horiz or near_vert) and not in_crevice:
                old_r = r

                # 动能增加一个电压阶跃（绝对值）
                Ek += abs(q) * U

                # 从动能计算新速度和半径
                v = (2 * Ek / m) ** 0.5
                r = abs(m * v / (q * B))

                # 计算从粒子位置到旧圆心的单位向量（以θ角为参考）
                θ_rad = θ * π / 180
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

                print(f"第{n}次加速: θ={θ}°, v={v:.2f}m/s, r={r:.2f}m, Δr={delta:.4f}m, {'vert' if near_vert else 'horiz'})")

                # 设置标志，直到粒子离开裂缝范围前都不再触发
                in_crevice = True

                # 刷新屏幕以便看到标记
                t.update()

            # 重置 in_crevice，当粒子远离所有裂缝时允许下一次触发
            if not (near_horiz or near_vert):
                in_crevice = False

            Revolve(center_x, center_y, θ, Revolve_direction)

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
    
    annotate_v.fd(30 * v / v1)
    
    # 绘制箭头
    annotate_v.rt(150)
    annotate_v.begin_fill()
    for i in range(3):
        annotate_v.fd(8)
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