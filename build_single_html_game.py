from __future__ import annotations

import base64
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def data_url(path: str) -> str:
    p = ROOT / path
    suffix = p.suffix.lower()
    mime = "image/jpeg" if suffix in {".jpg", ".jpeg"} else "image/gif" if suffix == ".gif" else "image/png"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")


grid = json.loads((ROOT / "原始地图_UI网格参数.json").read_text(encoding="utf-8"))

assets = {
    "map": data_url("ui_assets/original_map_for_game.jpg"),
    "mask": data_url("ui_assets/map_passability_mask.png"),
    "regions": data_url("地图区域划分.jpg"),
    "playerFront": data_url("ui_assets/player_matingti_front.png"),
    "playerBack": data_url("ui_assets/player_matingti_back.png"),
    "playerSide": data_url("ui_assets/player_matingti_side.png"),
    "fries": data_url("ui_assets/boss_1_薯条虫.png"),
    "burger": data_url("ui_assets/boss_2_汉堡豹.png"),
    "jelly": data_url("ui_assets/boss_3_可乐水母.png"),
    "rhino": data_url("ui_assets/boss_4_炸鸡犀牛.png"),
    "bat": data_url("ui_assets/boss_5_炸鸡翼蝠.png"),
    "turtle": data_url("ui_assets/boss_6_鸡块龟.png"),
    "hamster": data_url("ui_assets/boss_7_鸡米花仓鼠.png"),
    "lion": data_url("ui_assets/boss_8_原味鸡狮.png"),
    "owl": data_url("ui_assets/boss_9_蛋挞鸮.png"),
}

html = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
  <meta http-equiv="Cache-Control" content="no-store, no-cache, must-revalidate">
  <meta http-equiv="Pragma" content="no-cache">
  <meta http-equiv="Expires" content="0">
  <title>疯狂星期四：打工人突围记</title>
  <style>
    * {{ box-sizing: border-box; }}
    html, body {{ width: 100%; height: 100%; margin: 0; overflow: hidden; background: #152117; color: #253323; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", sans-serif; }}
    button, input {{ font: inherit; }}
    #gameCanvas {{ position: fixed; inset: 0; width: 100vw; height: 100vh; display: block; background: #162319; touch-action: none; }}
    .screen {{ position: fixed; inset: 0; z-index: 10; display: flex; align-items: center; justify-content: center; padding: 18px; background: linear-gradient(180deg, #fff8ed 0%, #f6f9e9 48%, #d9f0c8 100%); }}
    .panel {{ width: min(680px, 100%); max-height: min(780px, 94vh); overflow: auto; padding: 22px; border-radius: 18px; background: rgba(255,255,255,.9); border: 2px solid rgba(203,42,39,.14); box-shadow: 0 18px 50px rgba(65, 42, 17, .16); }}
    h1 {{ margin: 0 0 8px; color: #c72125; font-size: clamp(28px, 7vw, 46px); line-height: 1.05; letter-spacing: 0; }}
    .subtitle {{ margin: 0 0 18px; color: #5b6b42; font-size: 15px; line-height: 1.6; }}
    .section-title {{ margin: 18px 0 10px; font-weight: 800; color: #304427; }}
    .boss-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }}
    .boss-card {{ position: relative; display: grid; grid-template-columns: 52px minmax(0, 1fr) auto; gap: 10px; align-items: center; min-height: 76px; border: 2px solid #e7dfc8; background: #fffdf8; border-radius: 12px; padding: 9px; color: #2e3a27; cursor: pointer; transition: .16s ease; user-select: none; }}
    .boss-card img {{ width: 46px; height: 46px; object-fit: contain; flex: 0 0 auto; }}
    .boss-card strong {{ display: block; font-size: 14px; }}
    .boss-card span {{ display: block; margin-top: 3px; color: #71805d; font-size: 12px; line-height: 1.25; }}
    .boss-card.active {{ border-color: #cf262b; box-shadow: 0 8px 18px rgba(207,38,43,.12); transform: translateY(-1px); }}
    .boss-card.locked {{ opacity: .52; cursor: not-allowed; }}
    .boss-counter {{ display: grid; place-items: center; min-width: 32px; height: 32px; padding: 0 8px; border-radius: 999px; background: #f4f1e4; color: #304427; font-weight: 900; }}
    .boss-card.active .boss-counter {{ background: #cf262b; color: #fff; }}
    .boss-card.maxed .boss-counter {{ background: #304427; color: #fff; }}
    .boss-minus {{ position: absolute; right: -8px; top: -8px; width: 28px; height: 28px; border: 0; border-radius: 50%; background: #304427; color: #fff; font-size: 20px; line-height: 1; font-weight: 900; box-shadow: 0 6px 14px rgba(48,68,39,.25); cursor: pointer; display: none; pointer-events: auto; }}
    .boss-card.active .boss-minus {{ display: grid; place-items: center; }}
    .intensity-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }}
    .intensity-card {{ display: grid; align-content: center; gap: 2px; min-height: 56px; padding: 8px 10px; border-radius: 12px; border: 2px solid #e7dfc8; background: #fffdf8; color: #304427; font-weight: 900; text-align: center; cursor: pointer; transition: .16s ease; }}
    .intensity-card span {{ font-size: 11px; color: #7a8b66; font-weight: 800; line-height: 1.2; }}
    .intensity-card.active {{ border-color: #cf262b; background: #fff2f2; color: #cf262b; box-shadow: 0 8px 18px rgba(207,38,43,.1); }}
    .primary {{ width: 100%; min-height: 52px; margin-top: 18px; border: 0; border-radius: 14px; color: #fff; background: #cf262b; font-weight: 900; box-shadow: 0 10px 20px rgba(207,38,43,.24); }}
    .note {{ margin: 10px 0 0; color: #7a6f55; font-size: 12px; line-height: 1.5; }}
    #hud {{ position: fixed; inset: 0; z-index: 4; pointer-events: none; color: #fff; text-shadow: 0 1px 2px rgba(0,0,0,.32); }}
    .hud-top {{ position: absolute; top: max(10px, env(safe-area-inset-top)); left: 10px; right: 10px; display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; }}
    .hud-right {{ display: grid; gap: 8px; justify-items: end; }}
    .hud-pill {{ min-width: 120px; max-width: 172px; padding: 9px 10px; border-radius: 14px; background: rgba(21, 33, 23, .68); backdrop-filter: blur(8px); font-size: 13px; font-weight: 900; line-height: 1.2; }}
    .stat-row {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
    .hp-row {{ align-items: flex-start; }}
    .hp-logos {{ display: grid; grid-template-columns: repeat(5, 16px); gap: 4px; justify-content: end; min-width: 96px; }}
    .hp-logo {{ display: inline-grid; place-items: center; width: 16px; height: 16px; border-radius: 7px; background: rgba(255,255,255,.18); color: #ff4a57; box-shadow: inset 0 0 0 1px rgba(255,255,255,.2); font-size: 11px; line-height: 1; }}
    .shield-row {{ align-items: flex-start; }}
    .shield-logos {{ display: grid; grid-template-columns: repeat(5, 16px); gap: 4px; justify-content: end; min-width: 96px; }}
    .shield-logo {{ display: inline-grid; place-items: center; width: 16px; height: 16px; background: #3a7ee6; clip-path: polygon(50% 4%, 86% 18%, 78% 70%, 50% 94%, 22% 70%, 14% 18%); filter: drop-shadow(0 1px 1px rgba(0,0,0,.2)); }}
    .shield-logo.empty {{ opacity: .28; background: rgba(255,255,255,.5); }}
    .stat-icon {{ display: inline-grid; place-items: center; width: 22px; height: 22px; border-radius: 8px; background: rgba(255,255,255,.18); box-shadow: inset 0 0 0 1px rgba(255,255,255,.22); font-size: 14px; line-height: 1; }}
    .stat-icon.heart {{ color: #ff4a57; }}
    .stat-icon.shield {{ background: #3a7ee6; clip-path: polygon(50% 4%, 86% 18%, 78% 70%, 50% 94%, 22% 70%, 14% 18%); border-radius: 0; }}
    .stat-value {{ min-width: 24px; text-align: right; font-size: 18px; font-weight: 950; }}
    .exit-btn {{ position: absolute; top: max(12px, env(safe-area-inset-top)); left: 50%; transform: translateX(-50%); pointer-events: auto; border: 0; border-radius: 999px; min-height: 36px; min-width: 104px; padding: 0 16px; background: rgba(207,38,43,.92); color: #fff; font-size: 14px; font-weight: 950; box-shadow: 0 8px 16px rgba(80,24,24,.22); cursor: pointer; }}
    #miniMap {{ width: 124px; height: 220px; border-radius: 14px; border: 2px solid rgba(255,255,255,.9); background: #dcebcf; box-shadow: 0 10px 22px rgba(18,35,23,.22), inset 0 0 0 2px rgba(33,65,44,.14); overflow: hidden; }}
    #toast {{ position: absolute; left: 50%; bottom: max(22px, env(safe-area-inset-bottom)); transform: translateX(-50%); max-width: calc(100vw - 28px); padding: 9px 12px; border-radius: 999px; background: rgba(21,33,23,.7); font-size: 13px; opacity: 0; transition: opacity .2s ease; }}
    #result.screen {{ background: radial-gradient(circle at 50% 22%, rgba(247,214,74,.28), transparent 28%), linear-gradient(180deg, #fff7e6 0%, #e8f4d7 46%, #cbe9bf 100%); }}
    #result .panel {{ position: relative; width: min(520px, 100%); text-align: center; overflow: hidden; border-color: rgba(207,38,43,.22); background: rgba(255,253,248,.94); }}
    .result-scene {{ display: grid; grid-template-columns: 110px 1fr; align-items: center; gap: 16px; margin: -6px -4px 14px; padding: 14px; border-radius: 16px; background: linear-gradient(135deg, rgba(244,212,123,.34), rgba(115,185,149,.24)); border: 2px solid rgba(231,223,200,.8); }}
    .result-figure {{ width: 98px; height: 112px; object-fit: contain; filter: drop-shadow(0 12px 16px rgba(45,55,38,.22)); justify-self: center; }}
    .result-kicker {{ margin: 0 0 6px; color: #2f6b41; font-weight: 900; font-size: 14px; }}
    .result-death {{ display: none; width: fit-content; margin: 0 auto 8px; padding: 5px 10px; border-radius: 999px; background: rgba(207,38,43,.12); color: #c72125; border: 1px solid rgba(207,38,43,.24); font-size: 13px; font-weight: 900; }}
    #result.lose .result-death {{ display: inline-flex; align-items: center; justify-content: center; }}
    #result h2 {{ margin: 0; color: #c72125; font-size: clamp(34px, 8vw, 46px); line-height: 1.05; }}
    #resultCopy {{ margin: 10px 0 0; color: #4b6a3b; font-size: 16px; line-height: 1.55; }}
    .result-stats {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; margin: 16px 0 6px; }}
    .result-stat {{ padding: 10px 6px; border-radius: 12px; border: 2px solid #eadfc4; background: #fffdf8; }}
    .result-stat span {{ display: block; color: #7a8b66; font-size: 11px; font-weight: 850; line-height: 1.2; }}
    .result-stat strong {{ display: block; margin-top: 3px; color: #cf262b; font-size: 20px; line-height: 1; }}
    .result-actions {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 16px; }}
    #result .primary {{ margin-top: 0; }}
    #configBtn {{ background: #2f6b41; }}
    #result.lose h2, #result.lose .result-stat strong {{ color: #304427; }}
    #result.lose .result-scene {{ background: linear-gradient(135deg, rgba(207,38,43,.18), rgba(244,212,123,.24)); }}
    .hidden {{ display: none !important; }}
    @media (max-width: 430px) {{
      .screen {{ padding: 12px; }}
      .panel {{ padding: 16px; border-radius: 16px; }}
      .boss-grid {{ grid-template-columns: 1fr; }}
      .boss-card {{ min-height: 64px; }}
      .boss-card img {{ width: 40px; height: 40px; }}
      .intensity-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .result-scene {{ grid-template-columns: 1fr; gap: 8px; }}
      .result-stats {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .result-actions {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <canvas id="gameCanvas"></canvas>
  <div id="hud" class="hidden">
    <button id="exitBtn" class="exit-btn" type="button">退出游戏</button>
    <div class="hud-top">
      <canvas id="miniMap" width="186" height="330"></canvas>
      <div class="hud-right">
        <div class="hud-pill">
          <div class="stat-row hp-row"><span>生命</span><span class="hp-logos" id="hpLogos" aria-label="生命值"></span></div>
          <div class="stat-row shield-row"><span>护盾</span><span class="shield-logos" id="shieldLogos" aria-label="护盾值"></span></div>
        </div>
      </div>
    </div>
    <div id="toast">按住任意位置拖动移动</div>
  </div>
  <main id="start" class="screen">
    <section class="panel">
      <h1>疯狂星期四：打工人突围记</h1>
      <p class="subtitle">扮演马不停蹄，在快餐荒野里绕开食物动物 Boss，穿过草丛和窄路，从出口准点下班。</p>
      <div class="section-title">P0 Boss 类型</div>
      <div id="bossGrid" class="boss-grid"></div>
      <div class="section-title">选择星期四强度</div>
      <div id="intensityGrid" class="intensity-grid"></div>
      <button class="primary" id="startBtn">开始突围</button>
      <p class="note">单文件版已内嵌地图、遮罩和角色素材，可直接把这个 HTML 发给朋友打开游玩。P0 先实现汉堡豹、炸鸡犀牛、可乐水母、鸡块龟。当前版本：Boss 计数卡 v2。</p>
    </section>
  </main>
  <section id="result" class="screen hidden">
    <div class="panel">
      <div class="result-scene">
        <img id="resultMascot" class="result-figure" alt="">
        <div>
          <p id="resultKicker" class="result-kicker">准点下班</p>
          <p id="resultDeath" class="result-death"></p>
          <h2 id="resultTitle">突围成功</h2>
          <p id="resultCopy" class="subtitle"></p>
        </div>
      </div>
      <div id="resultStats" class="result-stats"></div>
      <div class="result-actions">
        <button class="primary" id="againBtn">再来一局</button>
        <button class="primary" id="configBtn">返回配置</button>
      </div>
    </div>
  </section>
  <script>
  const ASSETS = {json.dumps(assets, ensure_ascii=False)};
  const GRID = {json.dumps(grid, ensure_ascii=False)};
  const BOSS_DEFS = [
    {{ id: "fries", name: "薯条虫", img: ASSETS.fries, desc: "贴身持续啃咬", enabled: true }},
    {{ id: "burger", name: "汉堡豹", img: ASSETS.burger, desc: "直线冲刺，撞墙折返", enabled: true }},
    {{ id: "jelly", name: "可乐水母", img: ASSETS.jelly, desc: "水域弹出 2 格", enabled: true }},
    {{ id: "rhino", name: "炸鸡犀牛", img: ASSETS.rhino, desc: "红圈预警后震地", enabled: true }},
    {{ id: "bat", name: "炸鸡翼蝠", img: ASSETS.bat, desc: "树冠环形飞行", enabled: true }},
    {{ id: "turtle", name: "鸡块龟", img: ASSETS.turtle, desc: "碰到后旋转反弹", enabled: true }},
    {{ id: "hamster", name: "鸡米花仓鼠", img: ASSETS.hamster, desc: "跟随并啃草", enabled: true }},
    {{ id: "lion", name: "原味鸡狮", img: ASSETS.lion, desc: "警惕后直线追捕", enabled: true }},
    {{ id: "owl", name: "蛋挞鸮", img: ASSETS.owl, desc: "3x3 降落抓捕", enabled: true }}
  ];
  const INTENSITY_PRESETS = [
    {{ id: "normal", name: "普通星期四", total: 5, desc: "轻松摸鱼" }},
    {{ id: "crazy", name: "疯狂星期四", total: 8, desc: "标准突围" }},
    {{ id: "hell", name: "地狱星期四", total: 16, desc: "高压挑战" }},
    {{ id: "custom", name: "用户自定义", total: null, desc: "手动配比" }}
  ];
  const LOSE_LINES = [
    "Boss 们完成了今日绩效复盘。再来一局，把路线背下来。",
    "{{boss}} 击败了你，还顺手帮你提交了今日加班申请。",
    "下班路被拦截了，今日工牌暂时失去光泽。",
    "汉堡豹说这波冲刺很有 KPI，下次绕开它的直线。",
    "炸鸡犀牛的红圈不是装饰，看到预警就该撤。",
    "可乐水母在岸边蹲点成功，草丛才是你的朋友。",
    "鸡块龟转起来以后不讲道理，别把它当路障摸。",
    "这次没突出去，但你已经摸清一点快餐荒野的脾气。",
    "距离准点下班只差一口气，路线再短一点就赢了。"
  ];
  const BOSS_BY_ID = Object.fromEntries(BOSS_DEFS.map(item => [item.id, item]));
  const BOSS_NAMES = Object.fromEntries(BOSS_DEFS.map(item => [item.id, item.name]));
  const BOSS_COUNT_MAX = 4;
  const bossCounts = {{ fries: 1, burger: 1, jelly: 1, rhino: 1, bat: 1, turtle: 1, hamster: 1, lion: 1, owl: 0 }};
  let currentIntensity = "crazy";
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const mini = document.getElementById("miniMap");
  const miniCtx = mini.getContext("2d");
  const hud = document.getElementById("hud");
  const startScreen = document.getElementById("start");
  const resultScreen = document.getElementById("result");
  const hpLogos = document.getElementById("hpLogos");
  const shieldLogos = document.getElementById("shieldLogos");
  const toast = document.getElementById("toast");
  const resultMascot = document.getElementById("resultMascot");
  const resultKicker = document.getElementById("resultKicker");
  const resultDeath = document.getElementById("resultDeath");
  const resultStats = document.getElementById("resultStats");
  const cell = GRID.cell_size_px;
  const world = {{ w: GRID.image_width_px, h: GRID.image_height_px }};
  const img = {{}};
  const off = {{}};
  let state = "start";
  let last = 0;
  let camera = {{ x: 0, y: 0, scale: 1, shake: 0 }};
  let keys = new Set();
  let pointer = {{ active: false, id: null, sx: 0, sy: 0, x: 0, y: 0 }};
  let config = {{ bosses: ["fries", "burger", "jelly", "rhino", "bat", "turtle", "hamster", "lion"], count: 8 }};
  let player, bosses, armors, warnings, particles, obstacleShakes, grassSways, eatenGrass, rngSeed, elapsed = 0, loseLineCursor = 0, defeatedBy = null, startPoint = null, goalGuideTime = 0;

  function loadImage(src) {{
    return new Promise((resolve, reject) => {{
      const im = new Image();
      im.onload = () => resolve(im);
      im.onerror = reject;
      im.src = src;
    }});
  }}
  async function boot() {{
    for (const [k, v] of Object.entries(ASSETS)) img[k] = await loadImage(v);
    for (const k of ["mask", "regions"]) {{
      const c = document.createElement("canvas");
      c.width = img[k].width; c.height = img[k].height;
      const cx = c.getContext("2d", {{ willReadFrequently: true }});
      cx.drawImage(img[k], 0, 0);
      off[k] = {{ canvas: c, ctx: cx, data: cx.getImageData(0, 0, c.width, c.height).data }};
    }}
    buildStart();
    resize();
    requestAnimationFrame(loop);
  }}
  function buildStart() {{
    const grid = document.getElementById("bossGrid");
    grid.innerHTML = "";
    BOSS_DEFS.forEach((b, i) => {{
      if (!(b.id in bossCounts)) bossCounts[b.id] = 0;
      const card = document.createElement("div");
      card.className = "boss-card " + (b.enabled ? "enabled" : "locked");
      card.dataset.boss = b.id;
      card.innerHTML = `<img src="${{b.img}}" alt=""><div><strong>${{b.name}}</strong><span>${{b.desc}}</span></div><div class="boss-counter">0</div><button class="boss-minus" type="button" aria-label="减少${{b.name}}数量">-</button>`;
      if (b.enabled) {{
        card.addEventListener("click", () => changeBossCount(b.id, 1));
        card.querySelector(".boss-minus").addEventListener("click", (event) => {{
          event.stopPropagation();
          changeBossCount(b.id, -1);
        }});
      }}
      grid.appendChild(card);
    }});
    buildIntensity();
    renderBossCounts();
  }}
  function buildIntensity() {{
    const grid = document.getElementById("intensityGrid");
    grid.innerHTML = "";
    INTENSITY_PRESETS.forEach(preset => {{
      const card = document.createElement("button");
      card.type = "button";
      card.className = "intensity-card";
      card.dataset.intensity = preset.id;
      const countLabel = preset.total == null ? "自定义" : `${{preset.total}} 个 Boss`;
      card.innerHTML = `<strong>${{preset.name}}</strong><span>${{countLabel}} · ${{preset.desc}}</span>`;
      card.addEventListener("click", () => selectIntensity(preset.id));
      grid.appendChild(card);
    }});
  }}
  function selectIntensity(id) {{
    currentIntensity = id;
    const preset = INTENSITY_PRESETS.find(item => item.id === id);
    if (preset && preset.total != null) distributeBossCount(preset.total);
    renderBossCounts();
  }}
  function distributeBossCount(total) {{
    const activeIds = BOSS_DEFS.filter(item => item.enabled).map(item => item.id);
    activeIds.forEach(id => bossCounts[id] = 0);
    const cappedTotal = Math.min(total, activeIds.length * BOSS_COUNT_MAX);
    for (let i = 0; i < cappedTotal; i++) {{
      const available = activeIds.filter(id => bossCounts[id] < BOSS_COUNT_MAX);
      if (!available.length) break;
      bossCounts[available[i % available.length]]++;
    }}
  }}
  function changeBossCount(id, delta) {{
    currentIntensity = "custom";
    const nextCount = (bossCounts[id] || 0) + delta;
    bossCounts[id] = Math.max(0, Math.min(BOSS_COUNT_MAX, nextCount));
    if (delta > 0 && nextCount > BOSS_COUNT_MAX) showToast("单类 Boss 上限 4 个");
    renderBossCounts();
  }}
  function renderBossCounts() {{
    let total = 0;
    document.querySelectorAll(".boss-card").forEach(card => {{
      const id = card.dataset.boss;
      const count = bossCounts[id] || 0;
      total += count;
      card.classList.toggle("active", count > 0);
      card.classList.toggle("maxed", count >= BOSS_COUNT_MAX);
      card.querySelector(".boss-counter").textContent = count;
    }});
    document.querySelectorAll(".intensity-card").forEach(card => {{
      card.classList.toggle("active", card.dataset.intensity === currentIntensity);
    }});
    document.getElementById("startBtn").disabled = total <= 0;
    document.getElementById("startBtn").textContent = total > 0 ? `开始突围（${{total}} 个 Boss）` : "至少选择 1 个 Boss";
  }}
  function resize() {{
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.floor(innerWidth * dpr);
    canvas.height = Math.floor(innerHeight * dpr);
    canvas.style.width = innerWidth + "px";
    canvas.style.height = innerHeight + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    camera.scale = Math.min(innerWidth / (cell * 10), innerHeight / (cell * 20));
    camera.scale = Math.max(1, Math.min(camera.scale, 2.2));
  }}
  function rand() {{
    rngSeed = (rngSeed * 1664525 + 1013904223) >>> 0;
    return rngSeed / 4294967296;
  }}
  function pixel(dataObj, x, y) {{
    x = Math.max(0, Math.min(world.w - 1, x | 0));
    y = Math.max(0, Math.min(world.h - 1, y | 0));
    const i = (y * world.w + x) * 4;
    const d = dataObj.data;
    return [d[i], d[i + 1], d[i + 2], d[i + 3]];
  }}
  const REGION_COLORS = {{
    fence: [244, 212, 123],
    rock: [100, 100, 100],
    tree: [46, 116, 81],
    grass: [115, 185, 149],
    water: [115, 150, 185],
    background: [255, 255, 255]
  }};
  function nearestRegion(p) {{
    let best = "background", bestD = Infinity;
    for (const [name, c] of Object.entries(REGION_COLORS)) {{
      const d = (p[0]-c[0])*(p[0]-c[0]) + (p[1]-c[1])*(p[1]-c[1]) + (p[2]-c[2])*(p[2]-c[2]);
      if (d < bestD) {{ bestD = d; best = name; }}
    }}
    return best;
  }}
  function regionAt(x, y) {{
    const p = pixel(off.regions, x, y);
    return nearestRegion(p);
  }}
  function isPassable(x, y) {{
    const r = regionAt(x, y);
    return r === "background" || r === "grass";
  }}
  function canStand(x, y, r = 10) {{
    const samples = [
      [0, 0],
      [-r, 0],
      [r, 0],
      [0, -r],
      [0, r]
    ];
    let pass = 0;
    for (const [dx, dy] of samples) if (isPassable(x + dx, y + dy)) pass++;
    return pass >= 4;
  }}
  function findNearestStandable(x, y, r = 7) {{
    if (canStand(x, y, r)) return {{ x, y }};
    for (let radius = cell; radius <= cell * 12; radius += 4) {{
      for (let angle = 0; angle < Math.PI * 2; angle += Math.PI / 18) {{
        const nx = Math.max(12, Math.min(world.w - 12, x + Math.cos(angle) * radius));
        const ny = Math.max(12, Math.min(world.h - 12, y + Math.sin(angle) * radius));
        if (canStand(nx, ny, r)) return {{ x: nx, y: ny }};
      }}
    }}
    return {{ x, y }};
  }}
  function grassKey(x, y) {{ return `${{Math.round(x / cell)}}:${{Math.round(y / cell)}}`; }}
  function markGrassEaten(x, y) {{ eatenGrass.add(grassKey(x, y)); }}
  function isGrassEaten(x, y) {{ return eatenGrass && eatenGrass.has(grassKey(x, y)); }}
  function isGrass(x, y) {{ return regionAt(x, y) === "grass" && !isGrassEaten(x, y); }}
  function isWater(x, y) {{ return regionAt(x, y) === "water"; }}
  function findSpot(nearWater = false) {{
    for (let tries = 0; tries < 5000; tries++) {{
      const x = 40 + rand() * (world.w - 80);
      const y = 130 + rand() * (world.h - 230);
      const ds = Math.hypot(x - player.x, y - player.y);
      const de = Math.hypot(x - exit.x, y - exit.y);
      if (ds < 180 || de < 120 || !canStand(x, y, 13)) continue;
      if (nearWater) {{
        let ok = false;
        for (const a of [0, Math.PI / 2, Math.PI, Math.PI * 1.5]) if (isWater(x + Math.cos(a) * 36, y + Math.sin(a) * 36)) ok = true;
        if (!ok) continue;
      }}
      return {{ x, y }};
    }}
    return {{ x: 470, y: 840 }};
  }}
  function findWaterSpot() {{
    for (let tries = 0; tries < 5000; tries++) {{
      const x = 40 + rand() * (world.w - 80);
      const y = 130 + rand() * (world.h - 230);
      const ds = Math.hypot(x - player.x, y - player.y);
      const de = Math.hypot(x - exit.x, y - exit.y);
      if (ds < 180 || de < 120) continue;
      if (!isWater(x, y)) continue;
      let stableWater = true;
      for (const a of [0, Math.PI / 2, Math.PI, Math.PI * 1.5]) {{
        if (!isWater(x + Math.cos(a) * 16, y + Math.sin(a) * 16)) stableWater = false;
      }}
      if (!stableWater) continue;
      return {{ x, y }};
    }}
    return {{ x: 300, y: 440 }};
  }}
  const exit = {{ x: GRID.editor_markers.exit_cell_approx.x * cell + 12, y: GRID.editor_markers.exit_cell_approx.y * cell + 12, r: 34 }};
  function startGame() {{
    const selected = [];
    Object.entries(bossCounts).forEach(([id, count]) => {{
      for (let i = 0; i < count; i++) selected.push(id);
    }});
    config.bosses = selected.length ? selected : ["burger"];
    config.count = config.bosses.length;
    rngSeed = 123456789 + config.count * 97 + config.bosses.join("").length;
    const start = findNearestStandable(GRID.editor_markers.start_cell_approx.x * cell + 12, GRID.editor_markers.start_cell_approx.y * cell + 12, 7);
    startPoint = {{ x: start.x, y: start.y }};
    player = {{ x: start.x, y: start.y, dir: "front", hp: 10, shield: 0, inv: 0, hidden: false, hurtFlash: 0 }};
    elapsed = 0;
    defeatedBy = null;
    bosses = []; armors = []; warnings = []; particles = []; obstacleShakes = []; grassSways = []; eatenGrass = new Set();
    const armorCount = config.count >= 15 ? 7 : config.count >= 10 ? 5 : 4;
    for (let i = 0; i < armorCount; i++) armors.push({{ ...findSpot(false), taken: false, pulse: rand() * 10 }});
    for (let i = 0; i < config.count; i++) {{
      const type = config.bosses[i % config.bosses.length];
      const p = type === "jelly" ? findWaterSpot() : findSpot(false);
      bosses.push(makeBoss(type, p.x, p.y, i));
    }}
    state = "game";
    goalGuideTime = 7;
    startScreen.classList.add("hidden");
    resultScreen.classList.add("hidden");
    hud.classList.remove("hidden");
    showToast("目标：避开 Boss，沿小地图找到右上方出口");
    updateHud();
  }}
  function makeBoss(type, x, y, i) {{
    const dir = [[1,0],[-1,0],[0,1],[0,-1]][i % 4];
    const sizeMap = {{ rhino: 58, lion: 58, bat: 50, owl: 50, fries: 44, hamster: 44, turtle: 48, burger: 50, jelly: 48 }};
    return {{ type, x, y, ox: x, oy: y, vx: dir[0], vy: dir[1], phase: rand() * 5, cd: rand() * 2, state: "idle", stun: 0, inv: 0, size: sizeMap[type] || 48, angle: 0, warning: 0, bite: 0, attached: false, trail: [], targetX: x, targetY: y, skill: rand() * 3, active: true }};
  }}
  function getInputVector() {{
    let x = 0, y = 0;
    if (keys.has("arrowleft") || keys.has("a")) x--;
    if (keys.has("arrowright") || keys.has("d")) x++;
    if (keys.has("arrowup") || keys.has("w")) y--;
    if (keys.has("arrowdown") || keys.has("s")) y++;
    if (pointer.active) {{
      const dx = pointer.x - pointer.sx, dy = pointer.y - pointer.sy;
      if (Math.hypot(dx, dy) > 8) {{
        const len = Math.hypot(dx, dy);
        x = dx / len;
        y = dy / len;
      }}
    }}
    if (x || y) {{
      const len = Math.hypot(x, y);
      x /= len;
      y /= len;
    }}
    return {{ x, y }};
  }}
  function tryMove(obj, dx, dy, r = 12) {{
    if (!dx && !dy) return true;
    const nx = Math.max(8, Math.min(world.w - 8, obj.x + dx));
    const ny = Math.max(8, Math.min(world.h - 8, obj.y + dy));
    if (canStand(nx, ny, r)) {{ obj.x = nx; obj.y = ny; return true; }}
    if (canStand(obj.x + dx, obj.y, r)) {{ obj.x += dx; return true; }}
    if (canStand(obj.x, obj.y + dy, r)) {{ obj.y += dy; return true; }}
    const hitRegion = regionAt(nx, ny);
    if (obj === player && ["fence", "tree", "rock"].includes(hitRegion)) {{
      obstacleShakes.push({{ x: nx, y: ny, type: hitRegion, t: 0.36, dur: 0.36, size: hitRegion === "tree" ? 64 : 44 }});
    }}
    return false;
  }}
  function damage(amount, sourceType = null) {{
    if (player.inv > 0 || player.hidden) return;
    if (player.shield > 0) {{
      const used = Math.min(player.shield, amount);
      player.shield -= used; amount -= used;
    }}
    if (amount <= 0) {{
      updateHud();
      return;
    }}
    player.hp -= amount;
    player.inv = 1.0; player.hurtFlash = 0.25; camera.shake = 0.08;
    if (navigator.vibrate) navigator.vibrate(60);
    updateHud();
    if (player.hp <= 0) {{ defeatedBy = sourceType; endGame(false); }}
  }}
  function update(dt) {{
    elapsed += dt;
    const v = getInputVector();
    const speed = cell * 2;
    player.moving = Math.abs(v.x) + Math.abs(v.y) > 0.05;
    tryMove(player, v.x * speed * dt, v.y * speed * dt, 7);
    if (Math.abs(v.x) > Math.abs(v.y)) {{
      if (v.x < -0.1) player.dir = "left"; else if (v.x > 0.1) player.dir = "right";
    }} else {{
      if (v.y < -0.1) player.dir = "back"; else if (v.y > 0.1) player.dir = "front";
    }}
    player.hidden = isGrass(player.x, player.y);
    if (player.hidden && player.moving && (!grassSways.length || grassSways[grassSways.length - 1].t < 0.42)) {{
      grassSways.push({{ x: player.x, y: player.y, t: 0.62, dur: 0.62 }});
    }}
    player.inv = Math.max(0, player.inv - dt);
    player.hurtFlash = Math.max(0, player.hurtFlash - dt);
    goalGuideTime = Math.max(0, goalGuideTime - dt);
    camera.shake = Math.max(0, camera.shake - dt);
    obstacleShakes = obstacleShakes.filter(e => (e.t -= dt) > 0);
    grassSways = grassSways.filter(e => (e.t -= dt) > 0);
    for (const a of armors) {{
      a.pulse += dt;
      if (!a.taken && Math.hypot(player.x - a.x, player.y - a.y) < 26) {{
        a.taken = true; player.shield += 3; updateHud(); showToast("护盾 +3，打工人的工牌硬了一点");
      }}
    }}
    bosses.forEach(b => updateBoss(b, dt));
    warnings = warnings.filter(w => (w.t -= dt) > 0);
    particles = particles.filter(p => (p.t -= dt) > 0);
    if (Math.hypot(player.x - exit.x, player.y - exit.y) < exit.r) endGame(true);
    updateCamera();
  }}
  function updateBoss(b, dt) {{
    b.phase += dt; b.cd -= dt; b.inv = Math.max(0, b.inv - dt); b.stun = Math.max(0, b.stun - dt);
    const hitPlayer = Math.hypot(player.x - b.x, player.y - b.y) < (b.size * 0.46 + 12);
    if (!b.active) return;
    if (b.type === "fries") {{
      if (player.hidden && Math.hypot(player.x - b.x, player.y - b.y) < cell * 2.2) {{
        markGrassEaten(player.x, player.y);
        particles.push({{ x: player.x, y: player.y, t: .8, text: "啃草" }});
        b.active = false;
        return;
      }}
      if (hitPlayer) {{
        b.bite -= dt;
        if (b.bite <= 0) {{ damage(.34, b.type); b.bite = 3; particles.push({{ x: b.x, y: b.y, t: .7, text: "咬" }}); }}
      }} else {{
        if (rand() < .012) {{ const dirs = [[1,0],[-1,0],[0,1],[0,-1]]; const d = dirs[(rand()*4)|0]; b.vx=d[0]; b.vy=d[1]; }}
        if (!tryMove(b, b.vx * cell * .8 * dt, b.vy * cell * .8 * dt, 12)) {{ b.vx *= -1; b.vy *= -1; }}
      }}
    }} else if (b.type === "burger") {{
      const sp = cell * 2.4;
      if (b.cd < 0) {{ warnings.push({{ kind: "line", x: b.x, y: b.y, vx: b.vx, vy: b.vy, t: .35 }}); b.cd = 2.6; }}
      const moved = tryMove(b, b.vx * sp * dt, b.vy * sp * dt, 16);
      if (!moved || isGrass(b.x + b.vx * 16, b.y + b.vy * 16)) {{ b.vx *= -1; b.vy *= -1; b.cd = .4; }}
      if (hitPlayer && !player.hidden) damage(1, b.type);
    }} else if (b.type === "rhino") {{
      if (b.cd < 0) {{ b.warning = .55; b.cd = 3.6; warnings.push({{ kind: "circle", x: b.x, y: b.y, r: cell * 2, t: .55 }}); }}
      if (b.warning > 0) {{
        b.warning -= dt;
        if (b.warning <= 0 && Math.hypot(player.x - b.x, player.y - b.y) <= cell * 2) damage(1, b.type);
      }} else {{
        if (rand() < .01) {{ const dirs = [[1,0],[-1,0],[0,1],[0,-1]]; const d = dirs[(rand()*4)|0]; b.vx=d[0]; b.vy=d[1]; }}
        if (!tryMove(b, b.vx * cell * 1.2 * dt, b.vy * cell * 1.2 * dt, 18)) {{ b.vx *= -1; b.vy *= -1; }}
      }}
    }} else if (b.type === "jelly") {{
      if (b.cd < 0 && Math.hypot(player.x - b.x, player.y - b.y) < cell * 4) {{
        if (!player.hidden) {{
          const dx = player.x - b.x, dy = player.y - b.y;
          const ax = Math.abs(dx) > Math.abs(dy) ? Math.sign(dx) : 0;
          const ay = ax ? 0 : Math.sign(dy);
          warnings.push({{ kind: "line", x: b.x, y: b.y, vx: ax, vy: ay, t: .45, len: cell * 2 }});
          setTimeout(() => {{
            if (state === "game" && Math.abs((player.x - b.x) * ax + (player.y - b.y) * ay) < cell * 2.5 && Math.hypot(player.x - b.x, player.y - b.y) < cell * 3) damage(1, b.type);
          }}, 450);
        }}
        b.cd = 3.2;
      }}
      const nx = b.ox + Math.sin(b.phase) * 16;
      const ny = b.oy + Math.cos(b.phase * .7) * 12;
      if (isWater(nx, ny)) {{ b.x = nx; b.y = ny; }}
      else {{ b.ox = b.x; b.oy = b.y; }}
    }} else if (b.type === "bat") {{
      b.x = b.ox + Math.sin(b.phase * 1.1) * 10;
      b.y = b.oy + Math.cos(b.phase * 1.4) * 8;
      if (b.cd < 0) {{ b.state = "orbit"; b.skill = 5; b.cd = 10; }}
      if (b.state === "orbit") {{
        b.skill -= dt;
        warnings.push({{ kind: "orbit", x: b.x, y: b.y, r: cell * 2, t: .12 }});
        const ox = b.x + Math.cos(b.phase * 3) * cell * 2;
        const oy = b.y + Math.sin(b.phase * 3) * cell * 2;
        if (Math.hypot(player.x - ox, player.y - oy) < 28) damage(1, b.type);
        if (b.skill <= 0) b.state = "idle";
      }}
    }} else if (b.type === "hamster") {{
      const dx = player.x - b.x, dy = player.y - b.y;
      const dist = Math.hypot(dx, dy) || 1;
      if (dist < cell * 2.4) b.attached = true;
      if (b.attached && dist > cell * 1.4) tryMove(b, dx / dist * cell * 1.35 * dt, dy / dist * cell * 1.35 * dt, 12);
      if (player.hidden && b.attached && (!b.trail.length || b.trail[b.trail.length - 1] !== grassKey(player.x, player.y))) {{
        b.trail.push(grassKey(player.x, player.y));
        markGrassEaten(player.x, player.y);
        particles.push({{ x: player.x, y: player.y, t: .7, text: "秃" }});
        if (b.trail.length > 2) b.trail.shift();
      }}
    }} else if (b.type === "lion") {{
      const dx = player.x - b.x, dy = player.y - b.y;
      const dist = Math.hypot(dx, dy) || 1;
      if (b.state !== "chase" && dist < cell * 8 && !player.hidden) {{ b.state = "chase"; b.cd = 6; warnings.push({{ kind: "line", x: b.x, y: b.y, vx: dx / dist, vy: dy / dist, t: .35, len: Math.min(dist, cell * 8) }}); }}
      if (b.state === "chase") {{
        if (player.hidden || b.cd < 0 || dist > cell * 20) {{ b.state = "idle"; particles.push({{ x: b.x, y: b.y, t: .7, text: "?" }}); }}
        else {{
          tryMove(b, dx / dist * cell * 2 * dt, dy / dist * cell * 2 * dt, 18);
          if (hitPlayer) {{ damage(1, b.type); b.state = "idle"; b.x = b.ox; b.y = b.oy; }}
        }}
      }} else {{
        if (rand() < .01) {{ const dirs = [[1,0],[-1,0],[0,1],[0,-1]]; const d = dirs[(rand()*4)|0]; b.vx=d[0]; b.vy=d[1]; }}
        if (!tryMove(b, b.vx * cell * 1.1 * dt, b.vy * cell * 1.1 * dt, 18)) {{ b.vx *= -1; b.vy *= -1; }}
      }}
    }} else if (b.type === "owl") {{
      if (b.cd < 0) {{
        const tx = Math.max(40, Math.min(world.w - 40, player.x + (rand() - .5) * cell * 5));
        const ty = Math.max(140, Math.min(world.h - 140, player.y + (rand() - .5) * cell * 5));
        warnings.push({{ kind: "square", x: tx, y: ty, r: cell * 1.5, t: 3, source: b.type }});
        b.x = tx; b.y = ty - 80; b.targetX = tx; b.targetY = ty; b.cd = 60;
        setTimeout(() => {{
          if (state === "game" && !player.hidden && Math.abs(player.x - tx) < cell * 1.5 && Math.abs(player.y - ty) < cell * 1.5) damage(1, "owl");
        }}, 3000);
      }}
      b.x += (b.targetX - b.x) * .04; b.y += (b.targetY - 80 + Math.sin(b.phase * 2) * 10 - b.y) * .04;
    }} else if (b.type === "turtle") {{
      if (b.stun > 0) return;
      if (b.state === "idle" && hitPlayer) {{
        b.state = "spin";
        const dx = player.x - b.x, dy = player.y - b.y;
        if (Math.abs(dx) > Math.abs(dy)) {{ b.vx = Math.sign(dx) || 1; b.vy = 0; }} else {{ b.vx = 0; b.vy = Math.sign(dy) || 1; }}
        b.bounces = 0; b.cd = 4;
      }}
      if (b.state === "spin") {{
        b.angle += dt * 14;
        const moved = tryMove(b, b.vx * cell * 4 * dt, b.vy * cell * 4 * dt, 15);
        if (!moved) {{ b.vx *= -1; b.vy *= -1; b.bounces++; }}
        if (hitPlayer && !player.hidden) damage(1, b.type);
        if (b.bounces >= 2 || (b.cd -= dt) < 0) {{ b.state = "idle"; b.stun = 1.2; }}
      }}
    }}
  }}
  function updateCamera() {{
    const viewW = innerWidth / camera.scale, viewH = innerHeight / camera.scale;
    camera.x += (player.x - viewW / 2 - camera.x) * .15;
    camera.y += (player.y - viewH / 2 - camera.y) * .15;
    camera.x = Math.max(0, Math.min(world.w - viewW, camera.x));
    camera.y = Math.max(0, Math.min(world.h - viewH, camera.y));
  }}
  function render() {{
    ctx.clearRect(0, 0, innerWidth, innerHeight);
    if (state !== "game") return;
    const sx = camera.shake ? (Math.random() - .5) * camera.shake * 24 : 0;
    const sy = camera.shake ? (Math.random() - .5) * camera.shake * 24 : 0;
    ctx.save();
    ctx.translate(sx, sy);
    ctx.scale(camera.scale, camera.scale);
    ctx.translate(-camera.x, -camera.y);
    ctx.drawImage(img.map, 0, 0);
    drawObstacleShakes();
    drawGrassSways();
    drawExit();
    drawArmors();
    drawWarnings();
    bosses.forEach(drawBoss);
    drawPlayer();
    drawParticles();
    ctx.restore();
    if (player.hurtFlash > 0) {{
      ctx.fillStyle = `rgba(218, 31, 39, ${{player.hurtFlash * .7}})`;
      ctx.fillRect(0, 0, innerWidth, innerHeight);
    }}
    drawMiniMap();
    drawGoalGuide();
  }}
  function drawExit() {{
    ctx.save();
    ctx.globalAlpha = .88 + Math.sin(performance.now()/260) * .12;
    ctx.fillStyle = "#f7d64a";
    ctx.font = "900 22px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.shadowColor = "rgba(80, 42, 14, .35)";
    ctx.shadowBlur = 5;
    ctx.fillText("★", exit.x, exit.y - 25);
    ctx.fillStyle = "#cf262b";
    ctx.shadowBlur = 0;
    ctx.font = "900 16px sans-serif";
    ctx.fillText("出口", exit.x, exit.y + 2);
    ctx.restore();
  }}
  function drawArmors() {{
    for (const a of armors) if (!a.taken) {{
      ctx.save(); ctx.translate(a.x, a.y + Math.sin(a.pulse * 4) * 2);
      ctx.fillStyle = "#2f75d6"; ctx.strokeStyle = "#fff"; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(0,-15); ctx.lineTo(15,-8); ctx.lineTo(10,14); ctx.lineTo(0,20); ctx.lineTo(-10,14); ctx.lineTo(-15,-8); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.restore();
    }}
  }}
  function drawWarnings() {{
    for (const w of warnings) {{
      ctx.save(); ctx.globalAlpha = Math.min(.55, w.t * 1.5); ctx.fillStyle = "rgba(220,35,42,.42)"; ctx.strokeStyle = "rgba(220,35,42,.9)"; ctx.lineWidth = 3;
      if (w.kind === "circle") {{ ctx.beginPath(); ctx.arc(w.x, w.y, w.r, 0, Math.PI*2); ctx.fill(); ctx.stroke(); }}
      else if (w.kind === "square") {{ ctx.fillRect(w.x - w.r, w.y - w.r, w.r * 2, w.r * 2); ctx.strokeRect(w.x - w.r, w.y - w.r, w.r * 2, w.r * 2); }}
      else if (w.kind === "orbit") {{ ctx.setLineDash([8, 7]); ctx.beginPath(); ctx.arc(w.x, w.y, w.r, 0, Math.PI*2); ctx.stroke(); }}
      else {{ const len = w.len || cell * 5; ctx.beginPath(); ctx.moveTo(w.x, w.y); ctx.lineTo(w.x + w.vx * len, w.y + w.vy * len); ctx.stroke(); }}
      ctx.restore();
    }}
  }}
  function drawObstacleShakes() {{
    for (const e of obstacleShakes) {{
      const p = Math.max(0, e.t / e.dur);
      const amp = (e.type === "tree" ? 8 : 6) * p;
      const dx = Math.sin((1 - p) * Math.PI * 6) * amp;
      const s = e.size;
      ctx.save();
      ctx.beginPath();
      ctx.rect(e.x - s / 2, e.y - s / 2, s, s);
      ctx.clip();
      ctx.drawImage(img.map, dx, 0);
      ctx.restore();
    }}
  }}
  function drawGrassSways() {{
    for (const g of grassSways) {{
      const p = Math.max(0, g.t / g.dur);
      const sway = Math.sin((1 - p) * Math.PI * 5) * 7 * p;
      ctx.save();
      ctx.globalAlpha = .55 * p;
      ctx.strokeStyle = "rgba(39, 92, 55, .78)";
      ctx.lineWidth = 3;
      ctx.lineCap = "round";
      for (let i = -2; i <= 2; i++) {{
        const bx = g.x + i * 7;
        const by = g.y - 6 + Math.abs(i) * 2;
        ctx.beginPath();
        ctx.moveTo(bx, by + 18);
        ctx.quadraticCurveTo(bx + sway * .35, by + 7, bx + sway + i * 2, by - 8);
        ctx.stroke();
      }}
      ctx.restore();
    }}
  }}
  function drawParticles() {{
    ctx.save();
    ctx.font = "900 15px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    for (const p of particles) {{
      const alpha = Math.max(0, Math.min(1, p.t / .8));
      ctx.globalAlpha = alpha;
      ctx.fillStyle = "#fff8d8";
      ctx.strokeStyle = "rgba(41, 58, 34, .72)";
      ctx.lineWidth = 4;
      ctx.strokeText(p.text, p.x, p.y - 34 - (1 - alpha) * 18);
      ctx.fillText(p.text, p.x, p.y - 34 - (1 - alpha) * 18);
    }}
    ctx.restore();
  }}
  function drawSprite(im, x, y, w, h, flip=false, alpha=1, angle=0, sx=1, sy=1) {{
    ctx.save(); ctx.translate(x, y); ctx.rotate(angle); ctx.globalAlpha = alpha; ctx.scale((flip ? -1 : 1) * sx, sy); ctx.drawImage(im, -w/2, -h, w, h); ctx.restore();
  }}
  function drawBoss(b) {{
    if (!b.active) return;
    const map = {{ fries: img.fries, burger: img.burger, jelly: img.jelly, rhino: img.rhino, bat: img.bat, turtle: img.turtle, hamster: img.hamster, lion: img.lion, owl: img.owl }};
    const h = b.size * 1.25, w = b.size;
    let bob = Math.sin(b.phase * 4) * 2;
    let angle = 0;
    if (b.type === "jelly") bob = Math.sin(b.phase * 3) * 5;
    if (b.type === "bat" || b.type === "owl") bob = Math.sin(b.phase * 6) * 7;
    if (b.type === "turtle") {{ angle = b.state === "spin" ? b.angle : Math.sin(b.phase * 2) * .04; bob = b.state === "spin" ? 0 : Math.sin(b.phase * 2) * 2; }}
    ctx.save();
    ctx.globalAlpha = .18;
    ctx.fillStyle = "#102820";
    ctx.beginPath();
    ctx.ellipse(b.x, b.y + 14, w * .38, 7, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
    drawSprite(map[b.type], b.x, b.y + 16 + bob, w, h, b.vx > 0 && !["jelly", "owl"].includes(b.type), 1, angle);
  }}
  function drawPlayer() {{
    let im = img.playerFront, flip = false;
    if (player.dir === "back") im = img.playerBack;
    else if (player.dir === "left" || player.dir === "right") {{ im = img.playerSide; flip = player.dir === "right"; }}
    const alpha = player.hidden ? .48 : 1;
    const bob = Math.sin(last / 320) * 1.0;
    if (player.shield > 0) {{
      const pulse = .55 + Math.sin(last / 180) * .12;
      ctx.save();
      ctx.globalAlpha = player.hidden ? .45 : pulse;
      ctx.fillStyle = "rgba(45, 128, 245, .18)";
      ctx.strokeStyle = "rgba(130, 205, 255, .92)";
      ctx.lineWidth = 3;
      ctx.shadowColor = "rgba(65, 155, 255, .55)";
      ctx.shadowBlur = 10;
      ctx.beginPath();
      ctx.moveTo(player.x, player.y - 62);
      ctx.lineTo(player.x + 25, player.y - 48);
      ctx.lineTo(player.x + 21, player.y - 5);
      ctx.lineTo(player.x, player.y + 13);
      ctx.lineTo(player.x - 21, player.y - 5);
      ctx.lineTo(player.x - 25, player.y - 48);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }}
    if (player.inv > 0 && Math.floor(player.inv * 18) % 2 === 0) ctx.globalCompositeOperation = "screen";
    drawSprite(im, player.x, player.y + 20 + bob, 42, 74, flip, alpha);
    ctx.globalCompositeOperation = "source-over";
  }}
  function drawMiniMap() {{
    miniCtx.clearRect(0,0,mini.width,mini.height);
    miniCtx.save();
    miniCtx.imageSmoothingEnabled = true;
    miniCtx.imageSmoothingQuality = "high";
    miniCtx.drawImage(img.map, 0, 0, mini.width, mini.height);
    miniCtx.fillStyle = "rgba(255, 255, 255, .04)";
    miniCtx.fillRect(0, 0, mini.width, mini.height);
    const sx = mini.width/world.w, sy = mini.height/world.h;
    const viewW = innerWidth / camera.scale;
    const viewH = innerHeight / camera.scale;
    miniCtx.fillStyle = "rgba(255,255,255,.1)";
    miniCtx.fillRect(camera.x * sx, camera.y * sy, viewW * sx, viewH * sy);
    miniCtx.strokeStyle = "rgba(255,255,255,.92)";
    miniCtx.lineWidth = 1.4;
    miniCtx.strokeRect(camera.x * sx, camera.y * sy, viewW * sx, viewH * sy);
    miniCtx.fillStyle = "rgba(211, 34, 42, .95)";
    bosses.forEach(b => {{ miniCtx.beginPath(); miniCtx.arc(b.x*sx, b.y*sy, 2.2, 0, Math.PI*2); miniCtx.fill(); }});
    if (startPoint) {{
      miniCtx.save();
      miniCtx.translate(startPoint.x*sx, startPoint.y*sy);
      const startPulse = .8 + Math.sin(last / 220) * .2;
      miniCtx.globalAlpha = .95;
      miniCtx.fillStyle = "rgba(43, 120, 255, .18)";
      miniCtx.strokeStyle = "rgba(255,255,255,.96)";
      miniCtx.lineWidth = 2;
      miniCtx.beginPath(); miniCtx.arc(0, 0, 8 + startPulse * 2, 0, Math.PI*2); miniCtx.fill(); miniCtx.stroke();
      miniCtx.fillStyle = "#2b78ff";
      miniCtx.strokeStyle = "rgba(255,255,255,1)";
      miniCtx.lineWidth = 1.6;
      miniCtx.beginPath(); miniCtx.arc(0, 0, 5.6, 0, Math.PI*2); miniCtx.fill(); miniCtx.stroke();
      miniCtx.fillStyle = "rgba(20, 36, 30, .78)";
      roundRect(miniCtx, 7, -8, 26, 16, 8);
      miniCtx.fill();
      miniCtx.fillStyle = "rgba(255,255,255,.96)";
      miniCtx.font = "900 9px sans-serif";
      miniCtx.textBaseline = "middle";
      miniCtx.fillText("起点", 20, 0);
      miniCtx.restore();
    }}
    miniCtx.save();
    miniCtx.translate(exit.x*sx, exit.y*sy);
    miniCtx.globalAlpha = .86 + Math.sin(last / 180) * .14;
    miniCtx.fillStyle = "#f7d64a";
    miniCtx.strokeStyle = "rgba(90, 54, 12, .75)";
    miniCtx.lineWidth = 1.4;
    miniCtx.beginPath(); miniCtx.arc(0, 0, 4.2, 0, Math.PI*2); miniCtx.fill(); miniCtx.stroke();
    miniCtx.fillStyle = "rgba(255,255,255,.96)";
    miniCtx.font = "900 9px sans-serif";
    miniCtx.fillText("出", 5, 3);
    miniCtx.restore();
    miniCtx.fillStyle = "#2b78ff";
    miniCtx.strokeStyle = "rgba(255,255,255,.9)";
    miniCtx.lineWidth = 1.2;
    miniCtx.beginPath(); miniCtx.arc(player.x*sx, player.y*sy, 3.4, 0, Math.PI*2); miniCtx.fill(); miniCtx.stroke();
    miniCtx.restore();
  }}
  function drawGoalGuide() {{
    if (!goalGuideTime || state !== "game") return;
    const alpha = Math.min(1, goalGuideTime / 1.4);
    const ex = (exit.x - camera.x) * camera.scale;
    const ey = (exit.y - camera.y) * camera.scale;
    const sx0 = startPoint ? (startPoint.x - camera.x) * camera.scale : 0;
    const sy0 = startPoint ? (startPoint.y - camera.y) * camera.scale : 0;
    const visible = ex > 28 && ex < innerWidth - 28 && ey > 28 && ey < innerHeight - 28;
    ctx.save();
    ctx.globalAlpha = .9 * alpha;
    ctx.font = "900 14px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    if (startPoint && sx0 > 18 && sx0 < innerWidth - 18 && sy0 > 18 && sy0 < innerHeight - 18) {{
      ctx.save();
      ctx.globalAlpha = .88 * alpha;
      ctx.fillStyle = "rgba(43, 120, 255, .24)";
      ctx.strokeStyle = "rgba(255,255,255,.95)";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(sx0, sy0, 24 + Math.sin(last / 190) * 3, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "rgba(24, 49, 41, .86)";
      roundRect(ctx, sx0 - 44, sy0 - 54, 88, 28, 14);
      ctx.fill();
      ctx.fillStyle = "#fff8d8";
      ctx.fillText("起点", sx0, sy0 - 40);
      ctx.restore();
    }}
    if (!visible) {{
      const cx = innerWidth / 2, cy = innerHeight / 2;
      const ang = Math.atan2(ey - cy, ex - cx);
      const px = Math.max(72, Math.min(innerWidth - 72, cx + Math.cos(ang) * Math.min(innerWidth * .36, 230)));
      const py = Math.max(92, Math.min(innerHeight - 72, cy + Math.sin(ang) * Math.min(innerHeight * .34, 230)));
      ctx.translate(px, py);
      ctx.rotate(ang);
      ctx.fillStyle = "rgba(247, 214, 74, .95)";
      ctx.strokeStyle = "rgba(41, 58, 34, .85)";
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(22, 0); ctx.lineTo(-10, -15); ctx.lineTo(-4, 0); ctx.lineTo(-10, 15); ctx.closePath();
      ctx.stroke(); ctx.fill();
      ctx.rotate(-ang);
      ctx.fillStyle = "rgba(24, 49, 41, .86)";
      roundRect(ctx, -58, 24, 116, 30, 15);
      ctx.fill();
      ctx.fillStyle = "#fff8d8";
      ctx.fillText("去找出口", 0, 39);
    }} else {{
      ctx.fillStyle = "rgba(24, 49, 41, .8)";
      roundRect(ctx, ex - 54, ey - 54, 108, 28, 14);
      ctx.fill();
      ctx.fillStyle = "#fff8d8";
      ctx.fillText("出口在这里", ex, ey - 40);
    }}
    ctx.restore();
  }}
  function roundRect(c, x, y, w, h, r) {{
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + w, y, x + w, y + h, r);
    c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + w, y, r);
    c.closePath();
  }}
  function loop(t) {{
    const dt = Math.min(.04, (t - last) / 1000 || 0); last = t;
    if (state === "game") update(dt);
    render();
    requestAnimationFrame(loop);
  }}
  function updateHud() {{
    const hp = Math.max(0, Math.ceil(player.hp));
    const shield = Math.max(0, Math.ceil(player.shield));
    hpLogos.innerHTML = Array.from({{ length: hp }}, () => '<span class="hp-logo">♥</span>').join("");
    hpLogos.setAttribute("aria-label", `生命值 ${{hp}}`);
    shieldLogos.innerHTML = shield > 0
      ? Array.from({{ length: shield }}, () => '<span class="shield-logo"></span>').join("")
      : '<span class="shield-logo empty"></span>';
    shieldLogos.setAttribute("aria-label", `护盾值 ${{shield}}`);
  }}
  function showToast(text) {{ toast.textContent = text; toast.style.opacity = 1; clearTimeout(showToast.timer); showToast.timer = setTimeout(() => toast.style.opacity = 0, 2200); }}
  function endGame(win) {{
    state = "end"; hud.classList.add("hidden"); resultScreen.classList.remove("hidden");
    resultScreen.classList.toggle("win", win);
    resultScreen.classList.toggle("lose", !win);
    const defeatedBoss = BOSS_BY_ID[defeatedBy];
    const bossName = defeatedBoss ? defeatedBoss.name : "某位快餐 Boss";
    resultMascot.src = win ? ASSETS.player_front : (defeatedBoss ? defeatedBoss.img : ASSETS.rhino);
    resultMascot.alt = win ? "突围成功的打工人" : `击败你的${{bossName}}`;
    resultDeath.textContent = win ? "" : `死于：${{bossName}}`;
    resultKicker.textContent = win ? "准点下班" : "绩效复盘";
    document.getElementById("resultTitle").textContent = win ? "突围成功" : "下班失败";
    const loseLine = LOSE_LINES[loseLineCursor % LOSE_LINES.length].replace("{{boss}}", bossName);
    if (!win) loseLineCursor++;
    document.getElementById("resultCopy").textContent = win ? "你穿过快餐荒野，准点抵达出口。今天的工牌很硬。" : loseLine;
    const seconds = Math.max(1, Math.round(elapsed));
    resultStats.innerHTML = `
      <div class="result-stat"><span>用时</span><strong>${{seconds}}s</strong></div>
      <div class="result-stat"><span>Boss</span><strong>${{config.count}}</strong></div>
      <div class="result-stat"><span>生命</span><strong>${{Math.max(0, Math.ceil(player.hp))}}</strong></div>
      <div class="result-stat"><span>护盾</span><strong>${{player.shield}}</strong></div>
    `;
  }}
  function exitToConfig() {{
    state = "start";
    pointer.active = false;
    hud.classList.add("hidden");
    resultScreen.classList.add("hidden");
    startScreen.classList.remove("hidden");
  }}
  document.getElementById("startBtn").addEventListener("click", startGame);
  document.getElementById("againBtn").addEventListener("click", startGame);
  document.getElementById("configBtn").addEventListener("click", () => {{ resultScreen.classList.add("hidden"); startScreen.classList.remove("hidden"); state = "start"; }});
  document.getElementById("exitBtn").addEventListener("click", exitToConfig);
  addEventListener("resize", resize);
  addEventListener("keydown", e => keys.add(e.key.toLowerCase()));
  addEventListener("keyup", e => keys.delete(e.key.toLowerCase()));
  canvas.addEventListener("pointerdown", e => {{ if (state !== "game") return; pointer = {{ active: true, id: e.pointerId, sx: e.clientX, sy: e.clientY, x: e.clientX, y: e.clientY }}; canvas.setPointerCapture(e.pointerId); }});
  canvas.addEventListener("pointermove", e => {{ if (pointer.active && e.pointerId === pointer.id) {{ pointer.x = e.clientX; pointer.y = e.clientY; }} }});
  canvas.addEventListener("pointerup", e => {{ if (e.pointerId === pointer.id) pointer.active = false; }});
  canvas.addEventListener("pointercancel", () => pointer.active = false);
  boot();
  </script>
</body>
</html>
"""

(ROOT / "index.html").write_text(html, encoding="utf-8")
print("Wrote index.html", len(html))
