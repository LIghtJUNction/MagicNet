# MagicNet — 让连接，有方向

20 秒产品短片。光纤中的信号穿过网络地形，分成三条出口，再落到 MagicNet 的应用路由界面。影片用尺度、材质与运动方向串联镜头，在结尾保留清楚的品牌和项目入口。

## 画面与事实

- 光纤、地形和分流器是原创概念 CG，表达连接与选择；MagicNet 是软件，没有宣称这些物体是它的硬件。
- 应用页来自 MagicNet **v1.9.6 正式发布的 WebUI**。正式组件、解析器和样式保持原样，通过隔离的只读浏览器 bridge 提供演示数据。截图中的服务状态、应用与策略属于演示数据，画面已标注。
- Proxy、Direct、Bypass 三种应用策略可在维护源码的 `appPolicyRouteModel.ts`、`AppsPage.vue` 与行为合同中核对。
- 定位为 **Android root / arm64**。文案不包含速度、延迟、安全性或设备覆盖的未经测试承诺。

实现依据：[维护源码](https://github.com/LIghtJUNction/magicnet-android/tree/465457bbb72e98abd9f0133beb189efb1d6161b5)、[应用策略模型](https://github.com/LIghtJUNction/magicnet-android/blob/465457bbb72e98abd9f0133beb189efb1d6161b5/webui/src/components/pages/appPolicyRouteModel.ts)、[行为合同](../../../recipes/magicnet/BEHAVIOR.md)。

## 制作

`plan.json` 定义 20 秒、24 fps 的统一时间轴。`src/scenes.py` 构建有真实几何、反射、遮挡和景深的 Blender 场景。光脉冲沿稳定曲线运动；镜头之间通过方向、纹理和尺度衔接。`src/finish.py` 合成正式界面、逐词遮罩和短暂的局部分色；分色区域与原画面共用同一帧、同一采样位置。中段让画面承担叙事，界面镜头从全景推进到实际应用按钮。

正式成片使用 Blender 5.3 / EEVEE、NVIDIA RTX 4060 Laptop / Vulkan、原生 1920×1080、32 samples。素材没有通过低分辨率放大替代。Blender 4.3 路径用于初期材质验证。完成镜头渲染后，Python/Pillow 只负责二维合成，FFmpeg 负责 H.264/AAC 编码。

`score.json` 是本片的原创电子乐与动作声设计；`src/render-score.mjs` 来自 motion-skills 的 MIT 许可合成器。音乐和效果保留独立 WAV stems，音量处理采用本片的 −19 LUFS / −2 dBTP 目标；实际编码测量与审阅记录见 `delivery.json`。

采用的 motion-skills：导演总技能、scientific-macro-cinema、palette-led-montage、motion-sound-design、motion-soundtrack、github-video-embed。可复用的同帧分色与尺度接力方法保存在 motion-skills 的 palette-led-montage，产品内容仅在这里维护。

## 重建

需要 Blender 4.3+、Python 3、NumPy、Pillow、Node.js、FFmpeg、Noto Sans CJK、DejaVu Sans，以及可用的 Chromium。推荐使用支持 EEVEE 的 GPU。

```bash
cd docs/promo/signal-film
python3 src/prepare_assets.py
python3 src/capture_ui_headless.py
bash src/render.sh
```

Linux 混合显卡环境可在调用时显式选择 NVIDIA：

```bash
__NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia bash src/render.sh
```

捕获程序创建临时浏览器配置，不使用现有登录会话，不连接 Android 设备，也不执行真实 root 命令。所有原始帧、截图、音频和影片均在忽略目录中；Git 只保存可编辑源码、制作记录与固定发布链接。README 使用 Release 中的全宽 GIF，完整有声 MP4 单独提供。
