# 03 号分拣站 · 滚筒包装车间

[打开原生工程](GT_23617.blend)　·　[结构全景](Structure.png)　·　[机构细节](Detail.png)　·　[编辑任务与测点](EDIT.md)　·　[权属清单](assets.csv)

![车间主视图](Main.png)

沿输送线布置两对光电检测头，中央气缸带动带耐磨垫的横推板，网围挡后为检修通道与托盘区。本工程供反向设计可量测的 Blender 编辑题及验证生成结果。只模拟静态位置关系，包装不随推板运动。

## 1　打开及选择

用 Blender 5.0.0（Windows x64，build `a37564c4df7a`）打开 `GT_23617.blend`。默认 Main，相机视图以小键盘 0 切换。初始为材质色实体显示，F12 用 CPU Cycles 渲染。主图、结构和细节均为 1280 × 800 PNG，同版、同光照、行程 0，见[出图记录](evidence/renders.txt)。Outliner 按功能分组，3,310 个场景对象中有 3,295 个可选网格对象。查看任意背面时可用小键盘 / 隔离所选部件，或选中 Back 相机并按 Ctrl + 小键盘 0。

## 2　离线完整性

程序材质、网格、灯光、相机和控制全部内置。复制目录，启动带 `--offline-mode` 的全新 Blender 进程，打开工程并执行 File → External Data → Report Missing Files。实测缺失 0，外部资源路径 0，未使用外链库。见[复验日志](evidence/verification.txt)。换机后同一 Detail 构图应能看到滚筒高光、黄漆刃口和左下角青灰地坪，不能出现缺材质、紫色贴图或缺件。

## 3　原生编辑

选中 `00 Controls / CTRL_23617`，在对象属性的自定义属性里修改 `stroke_mm`。单属性驱动器控制 `11 Slide / Slide_Y` 的本地 Y，Limit Location 锁住横轨边界。原生父子层级与 2,412 个可调整 Bevel 均保留。134 份网格数据由重复件共享，如只改一件的网格，请先在对象数据属性点用户数使其独立。静态，无关键帧动画、骨骼 Rig、Simulation、Geometry Nodes 或烘焙缓存，无需 MP4。工程内没有需执行的 Python 文本。

## 4　空间、结构与表面复核

![工作站与码放关系](Structure.png)

|检查区域|在大纲视图中查找|实测与判据|
|---|---|---|
|围护及钢架|30 Steel envelope、31 Services|检查翼缘、腹板、柱脚、吊杆、管夹与卷帘门，进入厂房后方仍有实体构造。|
|输送与感测|12 Roller bed、13 Bridge and feet、14 Photoeyes|61 辊共 122 个端部轴承座。轴心 Z 835 mm，座底与梁顶均 770 mm，每端轴向覆盖 76 mm。逐端见[轴承读数](evidence/bearings.csv)。缺一端或不共轴即失败。|
|推板与支台|10 Fixed ram、11 Slide|[后视](evidence/A0.png)核对中杆、两导杆、背板和导套。[下视](evidence/Underside.png)核对悬臂、梁与轴端。[近地机位](evidence/Gauge.png)辅助看刃底，尺寸用网格测量。|
|围挡及堆位|20 Guard、21 Floor and markings、40 Dispatch|[通道俯视](evidence/Aisle.png)两条黄线内沿 Y 2.295 至 3.535 m，净宽 1.240 m，超过 1.20 m 下限。X −5.32 至 +5.32 m 连续，标线上方至 2.1 m 高无障碍包围盒。|
|干涉|三个离散工位|[网格检查](evidence/intersections.txt)在 0 全查，175、350 mm 查运动相关对。须无穿插，当前三档均未检出三角面交叉。先排除包围盒重叠不足 0.01 mm 的接触，未做连续动力学或实体完全包容求解。|

![滚筒、推板与环氧地面](Detail.png)

在 Shader Editor 分别选取 Drum_31 的 Zinc、Blade 的 Enamel 和 Slab 的 Epoxy。修改 Tint 色块、Roughness 数值和 Relief 的 Distance 控制颜色、粗糙度与起伏。三者粗糙度初值为 0.29、0.26、0.39，起伏距离分别为 0.380、0.125、0.870 mm。固定 Detail 机位观察反光宽度及微表面。逐一将粗糙度、起伏距离增加 40% 后还原，实测其他两组值不变。起伏使用法线扰动，不改变净空。

## 5　可执行的编辑题

按 [EDIT.md](EDIT.md) 输入 0 → 175 → 350 → 0 mm。实测板面 Y 为 340 → 165 → −10 → 340 mm，杆端为 395 → 220 → 45 → 395 mm。两者同向前移 350 mm。固定组矩阵最大差为 0，净空各档均为 5.000 mm，末端导杆超出后密封 66 mm。长度绝对误差须小于 0.02 mm，固定矩阵差须小于 1e−7。输入 −25 / 425 时停在 0 / 350。五个故障注入均被检出。背面起点与复位两幅 560 × 350 视图的 RGB 像素差为零。对照[原始读数](evidence/stroke.json)及四张背面定机位图。

## 6　权属与复验

[授权说明](RIGHTS.md)与[逐项资产](assets.csv)按 G1 对应，覆盖模型训练、评测、内部分析、改写加工及改编造题。校验值见 [SHA256SUMS](SHA256SUMS)。

可选复测命令如下。从解压目录运行，先创建三个空输出目录，分别命名为 testA、testB、testC。用本机 Blender 可执行文件代替命令名。脚本不保存源工程，输出目录每次须为新目录。测试通过时退出码为 0。

```text
blender --background --factory-startup --offline-mode -t 2 --python-exit-code 1 --python checks/verify.py -- testA . pictures
blender --background --factory-startup --offline-mode -t 2 --python-exit-code 1 --python checks/collision.py -- testB .
blender --background --factory-startup --offline-mode -t 2 --python-exit-code 1 --python checks/render.py -- testC . 1280 6 Detail
```


### 可移植副本

正式出图后，将另存窗口记忆的默认目录替换为相对位置。解压后的二进制数据仅这 32 个字节所在字段发生变化，场景内容一致。[元数据记录](evidence/metadata.txt) 列出变更前后 SHA256。正式三图与[背面四态记录](evidence/states.txt)使用出图版。包内工程重新执行了[测量](evidence/verification.txt)、[干涉检查](evidence/intersections.txt)和[原点对照](evidence/origins.txt)，逐端读数、行程数据和逐项清单与出图版完全相同。

[离线重渲](evidence/Reopen.png) 使用 Detail 同机位，640 × 400，6 采样。[运行记录](evidence/reopen.txt) 对应包内文件。与目录变更前同尺寸复渲的 RGB 像素一致。将正式细节图按 2 × 2 区域取均值后对比，三个通道平均绝对差分别为 5.334、4.432、4.868（8 位色阶），分辨率变化会改变边缘采样。原始命令保留测试工作目录名称，实际复测请用上方三条命令。
