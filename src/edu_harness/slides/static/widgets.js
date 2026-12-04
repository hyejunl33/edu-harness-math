/**
 * p5.js 3D (WEBGL) & 2D Interactive Manipulative Widgets for Elementary Math (Grades 1-2)
 * - Clock3D (WEBGL): Interactive 3D gear-coupled clock with orbit rotation & transparent gear view
 * - Pattern3D (WEBGL): Interactive 3D rotating geometric block sequence
 * - Clock2D: 1:12 gear-coupled analog clock with 5-min pastel bands, digital toggle, set_time/read_time
 * - Pattern2D: shape/color, number, and mini-clock sequence explorer with per-slot answers
 */

const BAND_COLORS = [
  "#FFE0B2", "#FFCCBC", "#F8BBD0", "#E1BEE7",
  "#D1C4E9", "#C5CAE9", "#BBDEFB", "#B2EBF2",
  "#B2DFDB", "#C8E6C9", "#DCEDC8", "#FFF9C4"
];

const SHAPE_COLORS = {
  red: "#EF4444",
  blue: "#3B82F6",
  yellow: "#F59E0B",
  green: "#10B981",
  purple: "#8B5CF6"
};

const PATTERN_LABEL_MAP = {
  "circle:red": "빨강 ●",
  "square:blue": "파랑 ■",
  "triangle:yellow": "노랑 ▲",
  "circle:green": "초록 ●",
  "square:purple": "보라 ■"
};

function createClock3DSketch(containerId, config) {
  return new p5((p) => {
    let totalMinutes = (config.hour % 12) * 60 + config.minute;
    let showGears = config.show_gears !== false;
    let showBands = config.show_5min_bands !== false;
    let autoSpin = false;
    let spinAngle = 0.25;

    function updateStatus() {
      const box = document.getElementById(`${containerId}-status`);
      if (!box) return;
      const norm = ((totalMinutes % 720) + 720) % 720;
      let h = Math.floor(norm / 60);
      if (h === 0) h = 12;
      const m = Math.round(norm % 60) % 60;
      const dig = box.querySelector("[data-digital]");
      if (dig) dig.textContent = `${h}시 ${String(m).padStart(2, "0")}분 (3D 마우스 드래그 회전)`;
    }

    p.setup = () => {
      const canvas = p.createCanvas(480, 390, p.WEBGL);
      canvas.parent(containerId);
      build3DControls();
      updateStatus();
    };

    function build3DControls() {
      const host = document.getElementById(`${containerId}-controls`);
      if (!host) return;
      host.innerHTML = "";
      const row = document.createElement("div");
      row.className = "widget-btn-row";

      [
        { label: "+5분", delta: 5 },
        { label: "+15분", delta: 15 },
        { label: "+30분", delta: 30 },
        { label: "+1시간", delta: 60 }
      ].forEach((b) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "w-btn";
        btn.textContent = b.label;
        btn.onclick = () => {
          totalMinutes = ((totalMinutes + b.delta) % 720 + 720) % 720;
          updateStatus();
        };
        row.appendChild(btn);
      });

      const gearBtn = document.createElement("button");
      gearBtn.type = "button";
      gearBtn.className = "w-btn secondary";
      gearBtn.textContent = showGears ? "3D 기어 투시 ON" : "3D 기어 투시 OFF";
      gearBtn.onclick = () => {
        showGears = !showGears;
        gearBtn.textContent = showGears ? "3D 기어 투시 ON" : "3D 기어 투시 OFF";
      };
      row.appendChild(gearBtn);

      const spinBtn = document.createElement("button");
      spinBtn.type = "button";
      spinBtn.className = "w-btn secondary";
      spinBtn.textContent = autoSpin ? "자동 회전 끄기" : "3D 자동 회전";
      spinBtn.onclick = () => {
        autoSpin = !autoSpin;
        spinBtn.textContent = autoSpin ? "자동 회전 끄기" : "3D 자동 회전";
      };
      row.appendChild(spinBtn);
      host.appendChild(row);
    }

    function draw3DGear(radius, teeth, angle, col) {
      p.push();
      p.rotateZ(angle);
      p.fill(col);
      p.noStroke();
      p.cylinder(radius, 8, 20, 1);
      for (let i = 0; i < teeth; i++) {
        const a = (i * p.TWO_PI) / teeth;
        p.push();
        p.rotateZ(a);
        p.translate(radius + 4, 0, 0);
        p.box(9, 6, 8);
        p.pop();
      }
      p.pop();
    }

    p.draw = () => {
      p.background("#FDF8F6");
      p.orbitControl(2, 2, 0.2);
      p.ambientLight(165);
      p.directionalLight(255, 255, 245, 0.4, 0.6, -1);

      if (autoSpin) spinAngle += 0.008;
      p.rotateY(Math.sin(spinAngle) * 0.38);
      p.rotateX(0.18);

      // Outer 3D wooden bezel torus
      p.push();
      p.fill("#F59E0B");
      p.noStroke();
      p.torus(145, 13, 36, 16);
      p.pop();

      // Dial base (semi-transparent when inspecting 3D gears)
      p.push();
      p.translate(0, 0, -6);
      p.rotateX(p.HALF_PI);
      p.fill(showGears ? [255, 255, 255, 165] : [255, 255, 255, 250]);
      p.noStroke();
      p.cylinder(140, 8, 36, 1);
      p.pop();

      // Optional 5-min colored 3D ring segments
      if (showBands) {
        for (let i = 0; i < 12; i++) {
          const ang = -p.HALF_PI + ((i + 0.5) * p.TWO_PI) / 12;
          p.push();
          p.translate(Math.cos(ang) * 120, Math.sin(ang) * 120, 2);
          p.fill(BAND_COLORS[i]);
          p.noStroke();
          p.box(16, 16, 4);
          p.pop();
        }
      }

      // 12 extruded hour pegs
      for (let h = 1; h <= 12; h++) {
        const ang = -p.HALF_PI + (h * p.TWO_PI) / 12;
        p.push();
        p.translate(Math.cos(ang) * 98, Math.sin(ang) * 98, 5);
        p.fill(h % 3 === 0 ? "#0F172A" : "#475569");
        p.noStroke();
        p.sphere(h % 3 === 0 ? 6.5 : 4.5);
        p.pop();
      }

      const norm = ((totalMinutes % 720) + 720) % 720;
      const mins = norm % 60;
      const hours = norm / 60;
      const minAngle = (mins / 60) * p.TWO_PI;
      const hourAngle = (hours / 12) * p.TWO_PI;

      // Internal 1:12 coupled gears visible behind dial
      if (showGears) {
        p.push();
        p.translate(0, 0, -18);
        draw3DGear(28, 10, minAngle, "#60A5FA");
        p.translate(64, 0, 0);
        draw3DGear(38, 14, -hourAngle * 4, "#F87171");
        p.pop();
      }

      // 3D Hour hand (red, shorter, raised at z=12)
      p.push();
      p.translate(0, 0, 12);
      p.rotateZ(hourAngle);
      p.translate(0, -34, 0);
      p.fill("#EF4444");
      p.noStroke();
      p.cylinder(4.5, 68, 12, 1);
      p.pop();

      // 3D Minute hand (blue, longer, raised at z=18)
      p.push();
      p.translate(0, 0, 18);
      p.rotateZ(minAngle);
      p.translate(0, -52, 0);
      p.fill("#2563EB");
      p.noStroke();
      p.cylinder(3, 104, 12, 1);
      p.pop();

      // Center cap
      p.push();
      p.translate(0, 0, 22);
      p.fill("#0F172A");
      p.noStroke();
      p.sphere(7);
      p.pop();
    };
  });
}

function createPattern3DSketch(containerId, config) {
  return new p5((p) => {
    const hiddenSet = new Set(config.hidden_indices || []);
    const selectedAnswers = {};
    const hiddenIndices = config.hidden_indices || [];
    let activeSlot = hiddenIndices.length > 0 ? hiddenIndices[0] : null;
    let rotY = 0;

    p.setup = () => {
      const canvas = p.createCanvas(520, 320, p.WEBGL);
      canvas.parent(containerId);
      buildControls();
    };

    function buildControls() {
      const host = document.getElementById(`${containerId}-controls`);
      const fb = document.getElementById(`${containerId}-status`);
      if (!host) return;
      host.innerHTML = "";
      const row = document.createElement("div");
      row.className = "widget-btn-row";
      (config.options || []).forEach((opt) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "w-btn";
        btn.textContent = PATTERN_LABEL_MAP[opt] || opt;
        btn.onclick = () => {
          if (activeSlot != null) selectedAnswers[activeSlot] = opt;
          const fbSpan = fb ? fb.querySelector("[data-feedback]") : null;
          if (fbSpan && activeSlot != null) {
            if (opt === config.sequence[activeSlot]) {
              fbSpan.textContent = "정답! 3D 입체 블록의 반복 마디를 정확히 찾았어요.";
              fbSpan.style.color = "#059669";
            } else {
              fbSpan.textContent = "마우스 드래그로 입체 도형을 돌려보며 반복 순서를 다시 확인해 봐요.";
              fbSpan.style.color = "#DC2626";
            }
          }
        };
        row.appendChild(btn);
      });
      host.appendChild(row);
    }

    p.draw = () => {
      p.background("#FDF8F6");
      p.orbitControl(2, 2, 0.2);
      p.ambientLight(170);
      p.directionalLight(255, 255, 250, 0.3, 0.6, -1);
      rotY += 0.015;

      const items = config.sequence || [];
      const spacing = 86;
      const startX = -((items.length - 1) * spacing) / 2;

      items.forEach((item, idx) => {
        const token = hiddenSet.has(idx) ? (selectedAnswers[idx] || "?") : item;
        p.push();
        p.translate(startX + idx * spacing, 0, 0);

        // Pedestal
        p.push();
        p.translate(0, 46, 0);
        p.fill("#E2E8F0");
        p.noStroke();
        p.box(58, 10, 58);
        p.pop();

        p.rotateY(rotY + idx * 0.3);
        p.rotateX(0.25);

        if (token === "?") {
          p.fill("#FDE68A");
          p.stroke("#D97706");
          p.strokeWeight(1.5);
          p.box(42);
        } else {
          const [shape, colorKey] = token.split(":");
          p.fill(SHAPE_COLORS[colorKey] || "#3B82F6");
          p.noStroke();
          if (shape === "circle") p.sphere(24);
          else if (shape === "triangle") p.cone(25, 46);
          else p.box(40);
        }
        p.pop();
      });
    };
  });
}

function createClockSketch(containerId, config) {
  return new p5((p) => {
    let totalMinutes = ((config.hour % 12) * 60 + config.minute);
    let showBands = Boolean(config.show_5min_bands);
    let showDigital = Boolean(config.show_digital);
    let gearCoupled = config.gear_coupled !== false;
    let draggingHand = null;
    let feedbackText = "";
    let feedbackOk = null;

    function formatTime(mins) {
      const norm = ((mins % 720) + 720) % 720;
      let h = Math.floor(norm / 60);
      if (h === 0) h = 12;
      const m = Math.round(norm % 60) % 60;
      return { h, m, text: `${h}시 ${String(m).padStart(2, "0")}분` };
    }

    function updateStatusUI() {
      const box = document.getElementById(`${containerId}-status`);
      if (!box) return;
      const { text } = formatTime(totalMinutes);
      const digitalEl = box.querySelector("[data-digital]");
      if (digitalEl) {
        digitalEl.textContent = showDigital ? text : "??시 ??분 (클릭해 확인)";
      }
      const fbEl = box.querySelector("[data-feedback]");
      if (fbEl) {
        fbEl.textContent = feedbackText;
        fbEl.style.color = feedbackOk === true ? "#059669" : feedbackOk === false ? "#DC2626" : "#475569";
      }
    }

    p.setup = () => {
      const canvas = p.createCanvas(380, 380);
      canvas.parent(containerId);
      p.angleMode(p.RADIANS);
      buildControls();
      updateStatusUI();
    };

    function buildControls() {
      const host = document.getElementById(`${containerId}-controls`);
      if (!host) return;
      host.innerHTML = "";

      const steps = [
        { label: "-5분", delta: -5 },
        { label: "-1분", delta: -1 },
        { label: "+1분", delta: 1 },
        { label: "+5분", delta: 5 },
        { label: "+30분", delta: 30 },
        { label: "+1시간", delta: 60 }
      ];
      const row1 = document.createElement("div");
      row1.className = "widget-btn-row";
      steps.forEach((s) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "w-btn";
        btn.textContent = s.label;
        btn.onclick = () => {
          totalMinutes = ((totalMinutes + s.delta) % 720 + 720) % 720;
          feedbackText = "";
          updateStatusUI();
        };
        row1.appendChild(btn);
      });
      host.appendChild(row1);

      const row2 = document.createElement("div");
      row2.className = "widget-btn-row";

      const oclockBtn = document.createElement("button");
      oclockBtn.type = "button";
      oclockBtn.className = "w-btn";
      oclockBtn.textContent = "정각(3시)";
      oclockBtn.onclick = () => { totalMinutes = 180; feedbackText = ""; updateStatusUI(); };
      row2.appendChild(oclockBtn);

      const halfBtn = document.createElement("button");
      halfBtn.type = "button";
      halfBtn.className = "w-btn";
      halfBtn.textContent = "30분(3시 30분)";
      halfBtn.onclick = () => { totalMinutes = 210; feedbackText = ""; updateStatusUI(); };
      row2.appendChild(halfBtn);

      const bandBtn = document.createElement("button");
      bandBtn.type = "button";
      bandBtn.className = "w-btn secondary";
      bandBtn.textContent = showBands ? "5분 색띠 끄기" : "5분 색띠 켜기";
      bandBtn.onclick = () => {
        showBands = !showBands;
        bandBtn.textContent = showBands ? "5분 색띠 끄기" : "5분 색띠 켜기";
      };
      row2.appendChild(bandBtn);

      const digBtn = document.createElement("button");
      digBtn.type = "button";
      digBtn.className = "w-btn secondary";
      digBtn.textContent = showDigital ? "시각 숨기기" : "시각 보기";
      digBtn.onclick = () => {
        showDigital = !showDigital;
        digBtn.textContent = showDigital ? "시각 숨기기" : "시각 보기";
        updateStatusUI();
      };
      row2.appendChild(digBtn);

      const gearBtn = document.createElement("button");
      gearBtn.type = "button";
      gearBtn.className = "w-btn secondary";
      gearBtn.textContent = gearCoupled ? "기어 연동 ON" : "기어 연동 OFF";
      gearBtn.onclick = () => {
        gearCoupled = !gearCoupled;
        gearBtn.textContent = gearCoupled ? "기어 연동 ON" : "기어 연동 OFF";
      };
      row2.appendChild(gearBtn);
      host.appendChild(row2);

      if (config.interactive_mode === "set_time" && config.target_hour != null) {
        const row3 = document.createElement("div");
        row3.className = "widget-btn-row";
        const checkBtn = document.createElement("button");
        checkBtn.type = "button";
        checkBtn.className = "w-btn primary";
        checkBtn.textContent = `목표(${config.target_hour}시 ${config.target_minute || 0}분) 확인`;
        checkBtn.onclick = () => {
          const { h, m } = formatTime(totalMinutes);
          const th = config.target_hour;
          const tm = config.target_minute || 0;
          if (h === th && m === tm) {
            feedbackOk = true;
            feedbackText = "정답! 짧은바늘과 긴바늘 위치를 아주 정확히 맞혔어요.";
          } else {
            feedbackOk = false;
            feedbackText = `현재 ${h}시 ${m}분이에요. 긴바늘과 짧은바늘의 칸을 다시 확인해 볼까요?`;
          }
          updateStatusUI();
        };
        row3.appendChild(checkBtn);
        host.appendChild(row3);
      } else if (config.interactive_mode === "read_time") {
        const row3 = document.createElement("div");
        row3.className = "widget-btn-row";
        const hInput = document.createElement("input");
        hInput.type = "number"; hInput.min = "1"; hInput.max = "12"; hInput.placeholder = "시";
        hInput.style.width = "58px";
        const mInput = document.createElement("input");
        mInput.type = "number"; mInput.min = "0"; mInput.max = "59"; mInput.placeholder = "분";
        mInput.style.width = "58px";
        const readBtn = document.createElement("button");
        readBtn.type = "button";
        readBtn.className = "w-btn primary";
        readBtn.textContent = "시각 읽기 확인";
        readBtn.onclick = () => {
          const { h, m } = formatTime(totalMinutes);
          if (Number(hInput.value) === h && Number(mInput.value || 0) === m) {
            feedbackOk = true;
            feedbackText = `정답! ${h}시 ${m}분을 정확히 읽었어요.`;
          } else {
            feedbackOk = false;
            feedbackText = "짧은바늘이 막 지난 숫자와 긴바늘의 5분 색띠를 다시 확인해 보세요.";
          }
          updateStatusUI();
        };
        row3.appendChild(hInput); row3.appendChild(document.createTextNode("시 "));
        row3.appendChild(mInput); row3.appendChild(document.createTextNode("분 "));
        row3.appendChild(readBtn);
        host.appendChild(row3);
      }
    }

    p.mousePressed = () => {
      const dx = p.mouseX - p.width / 2;
      const dy = p.mouseY - p.height / 2;
      const dist = Math.hypot(dx, dy);
      if (dist > 15 && dist < 175) draggingHand = dist > 85 ? "minute" : "hour";
    };

    p.mouseDragged = () => {
      if (!draggingHand) return;
      const dx = p.mouseX - p.width / 2;
      const dy = p.mouseY - p.height / 2;
      let angle = Math.atan2(dy, dx) + p.HALF_PI;
      if (angle < 0) angle += p.TWO_PI;

      if (draggingHand === "minute") {
        const newMin = Math.round((angle / p.TWO_PI) * 60) % 60;
        const curHourBlock = Math.floor(totalMinutes / 60);
        const oldMin = totalMinutes % 60;
        let hourShift = 0;
        if (gearCoupled) {
          if (oldMin > 45 && newMin < 15) hourShift = 1;
          else if (oldMin < 15 && newMin > 45) hourShift = -1;
        }
        totalMinutes = (((curHourBlock + hourShift) * 60 + newMin) % 720 + 720) % 720;
      } else {
        const newHour = Math.round((angle / p.TWO_PI) * 12) % 12;
        totalMinutes = newHour * 60 + (totalMinutes % 60);
      }
      feedbackText = "";
      updateStatusUI();
    };

    p.mouseReleased = () => { draggingHand = null; };

    p.draw = () => {
      p.background("#FFFFFF");
      const cx = p.width / 2;
      const cy = p.height / 2;
      const r = 158;

      p.push();
      p.translate(cx, cy);

      if (showBands) {
        for (let i = 0; i < 12; i++) {
          const a1 = -p.HALF_PI + (i * p.TWO_PI) / 12;
          const a2 = -p.HALF_PI + ((i + 1) * p.TWO_PI) / 12;
          p.fill(BAND_COLORS[i]);
          p.noStroke();
          p.arc(0, 0, r * 1.92, r * 1.92, a1, a2, p.PIE);
        }
      } else {
        p.fill("#FFFFFF"); p.noStroke(); p.circle(0, 0, r * 1.92);
      }

      p.fill(255, 255, 255, showBands ? 215 : 255);
      p.stroke("#334155");
      p.strokeWeight(5);
      p.circle(0, 0, r * 1.56);

      for (let i = 0; i < 60; i++) {
        const ang = -p.HALF_PI + (i * p.TWO_PI) / 60;
        const isHour = i % 5 === 0;
        p.stroke(isHour ? "#1E293B" : "#94A3B8");
        p.strokeWeight(isHour ? 3 : 1.5);
        p.line(
          Math.cos(ang) * (isHour ? r * 0.72 : r * 0.78),
          Math.sin(ang) * (isHour ? r * 0.72 : r * 0.78),
          Math.cos(ang) * (r * 0.84),
          Math.sin(ang) * (r * 0.84)
        );
      }

      p.textAlign(p.CENTER, p.CENTER);
      p.noStroke();
      for (let h = 1; h <= 12; h++) {
        const ang = -p.HALF_PI + (h * p.TWO_PI) / 12;
        p.fill("#0F172A"); p.textSize(19); p.textStyle(p.BOLD);
        p.text(String(h), Math.cos(ang) * (r * 0.58), Math.sin(ang) * (r * 0.58));
        if (showBands) {
          p.fill("#475569"); p.textSize(11); p.textStyle(p.NORMAL);
          p.text(h === 12 ? "60(0)" : String(h * 5), Math.cos(ang) * (r * 0.90), Math.sin(ang) * (r * 0.90));
        }
      }

      const norm = ((totalMinutes % 720) + 720) % 720;
      const mins = norm % 60;
      const hours = norm / 60;

      const hourAngle = -p.HALF_PI + ((gearCoupled ? hours : Math.floor(hours)) / 12) * p.TWO_PI;
      p.stroke("#EF4444"); p.strokeWeight(9); p.strokeCap(p.ROUND);
      p.line(0, 0, Math.cos(hourAngle) * (r * 0.45), Math.sin(hourAngle) * (r * 0.45));

      const minAngle = -p.HALF_PI + (mins / 60) * p.TWO_PI;
      p.stroke("#2563EB"); p.strokeWeight(5);
      p.line(0, 0, Math.cos(minAngle) * (r * 0.72), Math.sin(minAngle) * (r * 0.72));

      p.fill("#0F172A"); p.noStroke(); p.circle(0, 0, 14);
      p.pop();
    };
  });
}

function createPatternSketch(containerId, config) {
  return new p5((p) => {
    const hiddenIndices = config.hidden_indices || [];
    const hiddenSet = new Set(hiddenIndices);
    const selectedAnswers = {};
    let activeSlotIdx = hiddenIndices.length > 0 ? hiddenIndices[0] : null;

    function drawMiniClock(timeStr, x, y, size) {
      const [hStr, mStr] = timeStr.split(":");
      const h = Number(hStr) || 12;
      const m = Number(mStr) || 0;
      const r = size * 0.46;
      p.fill("#FFFFFF"); p.stroke("#334155"); p.strokeWeight(2);
      p.circle(x, y - 8, r * 2);
      const hAng = -p.HALF_PI + (((h % 12) + m / 60) / 12) * p.TWO_PI;
      const mAng = -p.HALF_PI + (m / 60) * p.TWO_PI;
      p.stroke("#EF4444"); p.strokeWeight(3);
      p.line(x, y - 8, x + Math.cos(hAng) * r * 0.5, y - 8 + Math.sin(hAng) * r * 0.5);
      p.stroke("#2563EB"); p.strokeWeight(2);
      p.line(x, y - 8, x + Math.cos(mAng) * r * 0.78, y - 8 + Math.sin(mAng) * r * 0.78);
      p.fill("#0F172A"); p.noStroke(); p.textAlign(p.CENTER, p.CENTER);
      p.textSize(12); p.textStyle(p.BOLD); p.text(timeStr, x, y + r + 8);
    }

    function drawToken(token, x, y, size, isActiveSlot) {
      if (token === "?") {
        p.fill(isActiveSlot ? "#FDE68A" : "#FEF3C7");
        p.stroke(isActiveSlot ? "#2563EB" : "#F59E0B");
        p.strokeWeight(3);
        p.rectMode(p.CENTER);
        p.rect(x, y, size, size, 10);
        p.fill("#B45309"); p.noStroke(); p.textAlign(p.CENTER, p.CENTER);
        p.textSize(24); p.text("?", x, y);
        return;
      }
      if (config.pattern_type === "clock_sequence" && token.includes(":")) {
        drawMiniClock(token, x, y, size);
        return;
      }
      if (token.includes(":")) {
        const [shape, colorKey] = token.split(":");
        p.fill(SHAPE_COLORS[colorKey] || "#3B82F6");
        p.stroke("#1E293B"); p.strokeWeight(2);
        if (shape === "circle") p.circle(x, y, size * 0.85);
        else if (shape === "square") { p.rectMode(p.CENTER); p.rect(x, y, size * 0.8, size * 0.8, 6); }
        else if (shape === "triangle") {
          const r = size * 0.45;
          p.triangle(x, y - r, x - r * 0.9, y + r * 0.75, x + r * 0.9, y + r * 0.75);
        }
        return;
      }
      p.fill("#EFF6FF"); p.stroke("#2563EB"); p.strokeWeight(2);
      p.rectMode(p.CENTER); p.rect(x, y, size * 1.15, size * 0.85, 10);
      p.fill("#1E3A8A"); p.noStroke(); p.textAlign(p.CENTER, p.CENTER);
      p.textSize(18); p.textStyle(p.BOLD); p.text(token, x, y);
    }

    p.setup = () => {
      const canvas = p.createCanvas(520, 210);
      canvas.parent(containerId);
      buildControls();
    };

    function evaluateSlots() {
      const fb = document.getElementById(`${containerId}-status`);
      const fbSpan = fb ? fb.querySelector("[data-feedback]") : null;
      if (!fbSpan || hiddenIndices.length === 0) return;
      if (!hiddenIndices.every((idx) => selectedAnswers[idx] != null)) {
        fbSpan.textContent = "빈칸을 모두 채운 뒤 규칙을 확인해 보세요.";
        fbSpan.style.color = "#475569";
        return;
      }
      const ok = hiddenIndices.every((idx) => selectedAnswers[idx] === config.sequence[idx]);
      fbSpan.textContent = ok
        ? "정답! 반복 마디와 변화 규칙을 정확히 찾았어요."
        : "규칙이 어떻게 반복·변화하는지 앞의 순서를 다시 살펴볼까요?";
      fbSpan.style.color = ok ? "#059669" : "#DC2626";
    }

    function buildControls() {
      const host = document.getElementById(`${containerId}-controls`);
      if (!host) return;
      host.innerHTML = "";
      if (hiddenIndices.length > 1) {
        const sRow = document.createElement("div");
        sRow.className = "widget-btn-row";
        hiddenIndices.forEach((slotIdx, order) => {
          const sb = document.createElement("button");
          sb.type = "button"; sb.className = "w-btn secondary";
          sb.textContent = `빈칸 ${order + 1} 선택`;
          sb.onclick = () => { activeSlotIdx = slotIdx; };
          sRow.appendChild(sb);
        });
        host.appendChild(sRow);
      }
      const oRow = document.createElement("div");
      oRow.className = "widget-btn-row";
      (config.options || []).forEach((opt) => {
        const btn = document.createElement("button");
        btn.type = "button"; btn.className = "w-btn";
        btn.textContent = PATTERN_LABEL_MAP[opt] || opt;
        btn.onclick = () => {
          if (activeSlotIdx != null) {
            selectedAnswers[activeSlotIdx] = opt;
            const next = hiddenIndices.find((idx) => selectedAnswers[idx] == null);
            if (next != null) activeSlotIdx = next;
          }
          evaluateSlots();
        };
        oRow.appendChild(btn);
      });
      host.appendChild(oRow);
    }

    p.draw = () => {
      p.background("#FFFFFF");
      const items = config.sequence || [];
      const n = Math.max(items.length, 1);
      const spacing = Math.min(88, (p.width - 40) / n);
      const startX = (p.width - spacing * (n - 1)) / 2;
      items.forEach((item, idx) => {
        const token = hiddenSet.has(idx) ? (selectedAnswers[idx] || "?") : item;
        drawToken(token, startX + idx * spacing, p.height / 2, Math.min(58, spacing * 0.76), idx === activeSlotIdx);
      });
    };
  });
}

function createConcept3DSketch(containerId, config) {
  return new p5((p) => {
    const nodes = config.nodes || [];
    let selectedIdx = 0;
    let autoSpin = config.auto_spin !== false;
    let spinY = 0.35;
    let tiltX = -0.22;

    function updateStatus() {
      const box = document.getElementById(`${containerId}-status`);
      if (!box) return;
      const fb = box.querySelector("[data-feedback]");
      const active = nodes[selectedIdx];
      if (fb && active) {
        fb.innerHTML = `<span style="color:#be185d;">● [${active.label}]</span> <span style="color:#0f172a;">${active.detail}</span>`;
      }
    }

    function buildControls() {
      const host = document.getElementById(`${containerId}-controls`);
      if (!host) return;
      host.innerHTML = "";
      const row = document.createElement("div");
      row.className = "widget-btn-row";

      nodes.forEach((n, idx) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = idx === selectedIdx ? "w-btn primary" : "w-btn";
        btn.textContent = `${idx + 1}. ${n.label}`;
        btn.onclick = () => {
          selectedIdx = idx;
          buildControls();
          updateStatus();
        };
        row.appendChild(btn);
      });

      const spinBtn = document.createElement("button");
      spinBtn.type = "button";
      spinBtn.className = "w-btn secondary";
      spinBtn.textContent = autoSpin ? "3D 회전 정지" : "3D 자동 회전";
      spinBtn.onclick = () => {
        autoSpin = !autoSpin;
        spinBtn.textContent = autoSpin ? "3D 회전 정지" : "3D 자동 회전";
      };
      row.appendChild(spinBtn);
      host.appendChild(row);
    }

    p.setup = () => {
      const canvas = p.createCanvas(480, 390, p.WEBGL);
      canvas.parent(containerId);
      buildControls();
      updateStatus();
    };

    p.mouseDragged = () => {
      if (p.mouseX >= 0 && p.mouseX <= p.width && p.mouseY >= 0 && p.mouseY <= p.height) {
        spinY += (p.mouseX - p.pmouseX) * 0.012;
        tiltX = p.constrain(tiltX + (p.mouseY - p.pmouseY) * 0.008, -0.9, 0.9);
      }
    };

    p.draw = () => {
      p.background("#FFF7F9");
      p.ambientLight(165);
      p.directionalLight(255, 250, 252, 0.35, 0.45, -1);
      p.pointLight(229, 110, 148, -140, -100, 180);
      p.pointLight(99, 91, 255, 140, 110, 160);

      if (autoSpin) spinY += 0.009;
      p.rotateX(tiltX);
      p.rotateY(spinY);

      // Orbit rings
      p.push();
      p.noFill();
      p.stroke(229, 110, 148, 95);
      p.strokeWeight(1.8);
      p.rotateX(p.HALF_PI * 0.85);
      p.torus(118, 1.4, 36, 8);
      p.pop();

      p.push();
      p.noFill();
      p.stroke(99, 91, 255, 70);
      p.strokeWeight(1.4);
      p.rotateX(p.HALF_PI * 0.35);
      p.rotateZ(0.45);
      p.torus(124, 1.1, 36, 8);
      p.pop();

      // Central core prism (octahedron-like rotated box)
      p.push();
      p.rotateY(-spinY * 1.4);
      p.rotateX(p.frameCount * 0.01);
      p.noStroke();
      p.specularMaterial(229, 110, 148);
      p.shininess(40);
      p.box(44);
      p.pop();

      // Orbiting concept nodes with connecting beams
      const count = Math.max(nodes.length, 1);
      const radius = 118;
      nodes.forEach((node, idx) => {
        const angle = (idx * p.TWO_PI) / count;
        const x = Math.cos(angle) * radius;
        const z = Math.sin(angle) * radius;
        const y = Math.sin(p.frameCount * 0.03 + idx * 1.4) * 20;
        const isSel = idx === selectedIdx;

        // Beam from core to node
        p.push();
        p.stroke(isSel ? "#635BFF" : "#E56E94");
        p.strokeWeight(isSel ? 3.2 : 1.5);
        p.line(0, 0, 0, x, y, z);
        p.pop();

        // 3D Node solid
        p.push();
        p.translate(x, y, z);
        p.noStroke();
        p.fill(node.color || (isSel ? "#635BFF" : "#E56E94"));
        const size = isSel ? 28 : 19;
        if (idx % 3 === 0) p.sphere(size);
        else if (idx % 3 === 1) { p.rotateY(p.frameCount * 0.02); p.box(size * 1.5); }
        else { p.rotateX(p.HALF_PI); p.cylinder(size * 0.9, size * 1.6); }

        if (isSel) {
          p.noFill();
          p.stroke("#635BFF");
          p.strokeWeight(2);
          p.rotateX(p.frameCount * 0.03);
          p.torus(size + 11, 1.5, 24, 8);
        }
        p.pop();
      });
    };
  });
}

function createInteractiveBoardSketch(containerId, config) {
  return new p5((p) => {
    const buckets = config.buckets || ["분류 A", "분류 B"];
    const items = config.items || [];
    let currentItemIdx = 0;
    const placements = {}; // idx -> 0 or 1
    let lastMsg = "카드를 선택해 알맞은 영역으로 분류해 보세요!";
    let lastColor = "#1e293b";

    function updateStatus() {
      const box = document.getElementById(`${containerId}-status`);
      if (!box) return;
      const fb = box.querySelector("[data-feedback]");
      if (fb) {
        fb.style.color = lastColor;
        fb.textContent = lastMsg;
      }
    }

    function placeCurrent(bucketIdx) {
      if (currentItemIdx >= items.length) return;
      const item = items[currentItemIdx];
      placements[currentItemIdx] = bucketIdx;
      const ok = item.correct_bucket === bucketIdx;
      lastColor = ok ? "#059669" : "#d97706";
      lastMsg = ok
        ? `정답! '${item.label}' → ${buckets[bucketIdx]} (${item.explanation || "핵심 속성에 잘 맞아요!"})`
        : `다시 생각해 봐요! '${item.label}'의 핵심 특징을 살펴보고 다른 영역과 비교해 보세요.`;
      if (ok) {
        const nextUnplaced = items.findIndex((_, i) => placements[i] !== items[i].correct_bucket);
        currentItemIdx = nextUnplaced >= 0 ? nextUnplaced : items.length;
      }
      buildControls();
      updateStatus();
    }

    function buildControls() {
      const host = document.getElementById(`${containerId}-controls`);
      if (!host) return;
      host.innerHTML = "";
      const row = document.createElement("div");
      row.className = "widget-btn-row";

      buckets.forEach((bName, bIdx) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = bIdx === 0 ? "w-btn primary" : "w-btn secondary";
        btn.textContent = `→ [${bName}]에 넣기`;
        btn.onclick = () => placeCurrent(bIdx);
        row.appendChild(btn);
      });

      const resetBtn = document.createElement("button");
      resetBtn.type = "button";
      resetBtn.className = "w-btn";
      resetBtn.textContent = "처음부터 다시";
      resetBtn.onclick = () => {
        Object.keys(placements).forEach((k) => delete placements[k]);
        currentItemIdx = 0;
        lastColor = "#1e293b";
        lastMsg = "카드를 다시 분류해 보아요!";
        buildControls();
        updateStatus();
      };
      row.appendChild(resetBtn);
      host.appendChild(row);
    }

    p.setup = () => {
      const canvas = p.createCanvas(480, 340);
      canvas.parent(containerId);
      p.textFont("Noto Sans KR, sans-serif");
      buildControls();
      updateStatus();
    };

    p.draw = () => {
      p.background("#FFFBFD");

      // Header title
      p.noStroke();
      p.fill("#831843");
      p.textAlign(p.CENTER, p.TOP);
      p.textSize(14);
      p.textStyle(p.BOLD);
      p.text(config.title || "핵심 개념 탐구 분류 보드", p.width / 2, 12);

      // Active card stage at top
      const done = currentItemIdx >= items.length;
      p.fill(done ? "#ECFDF5" : "#FFF0F5");
      p.stroke(done ? "#10B981" : "#E56E94");
      p.strokeWeight(2);
      p.rect(24, 38, p.width - 48, 62, 14);
      p.noStroke();
      p.fill(done ? "#065F46" : "#1A1D24");
      p.textAlign(p.CENTER, p.CENTER);
      p.textSize(15);
      const activeText = done
        ? "🎉 모든 탐구 카드를 바르게 분류했어요!"
        : `탐구 카드 (${currentItemIdx + 1}/${items.length}): ${items[currentItemIdx].label}`;
      p.text(activeText, p.width / 2, 69);

      // Two interactive classification buckets
      const bucketColors = [
        { bg: "#EEF2FF", border: "#635BFF", title: "#3730A3" },
        { bg: "#FFF1F2", border: "#E56E94", title: "#9D174D" }
      ];
      const bw = (p.width - 60) / 2;
      buckets.forEach((bName, bIdx) => {
        const bx = 24 + bIdx * (bw + 12);
        const by = 116;
        const bh = 206;
        const col = bucketColors[bIdx % 2];

        p.fill(col.bg);
        p.stroke(col.border);
        p.strokeWeight(2);
        p.rect(bx, by, bw, bh, 16);

        p.noStroke();
        p.fill(col.title);
        p.textAlign(p.CENTER, p.TOP);
        p.textSize(13.5);
        p.textStyle(p.BOLD);
        p.text(bName, bx + bw / 2, by + 12);

        // Render placed cards inside bucket
        let slotY = by + 40;
        items.forEach((item, idx) => {
          if (placements[idx] !== bIdx) return;
          const ok = item.correct_bucket === bIdx;
          p.fill("#FFFFFF");
          p.stroke(ok ? "#10B981" : "#F59E0B");
          p.strokeWeight(1.5);
          p.rect(bx + 10, slotY, bw - 20, 30, 8);
          p.noStroke();
          p.fill("#1E293B");
          p.textAlign(p.LEFT, p.CENTER);
          p.textSize(11.5);
          p.textStyle(p.NORMAL);
          const mark = ok ? "✓ " : "△ ";
          const label = item.label.length > 15 ? item.label.slice(0, 14) + "…" : item.label;
          p.text(mark + label, bx + 18, slotY + 15);
          slotY += 36;
        });
      });
    };
  });
}

window.mountWidgetForSlide = function mountWidgetForSlide(containerId, widgetConfig) {
  if (!widgetConfig) return null;
  if (widgetConfig.widget_type === "clock3d") return createClock3DSketch(containerId, widgetConfig);
  if (widgetConfig.widget_type === "pattern3d") return createPattern3DSketch(containerId, widgetConfig);
  if (widgetConfig.widget_type === "clock") return createClockSketch(containerId, widgetConfig);
  if (widgetConfig.widget_type === "pattern") return createPatternSketch(containerId, widgetConfig);
  if (widgetConfig.widget_type === "concept3d") return createConcept3DSketch(containerId, widgetConfig);
  if (widgetConfig.widget_type === "interactive_board") return createInteractiveBoardSketch(containerId, widgetConfig);
  return null;
};
