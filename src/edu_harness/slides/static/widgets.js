/**
 * p5.js Interactive Manipulative Widgets for Elementary Math (Grades 1-2)
 * - ClockWidget: 1:12 gear-coupled hour & minute hands, 5-min color bands,
 *   digital clock hide/reveal, 정각/30분 presets, set_time & read_time missions.
 * - PatternWidget: shape/color, number, and mini-clock sequence rule explorer
 *   with independent per-slot answers.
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
      const canvas = p.createCanvas(420, 420);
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
      oclockBtn.onclick = () => {
        totalMinutes = 3 * 60;
        feedbackText = "";
        updateStatusUI();
      };
      row2.appendChild(oclockBtn);

      const halfBtn = document.createElement("button");
      halfBtn.type = "button";
      halfBtn.className = "w-btn";
      halfBtn.textContent = "30분(3시 30분)";
      halfBtn.onclick = () => {
        totalMinutes = 3 * 60 + 30;
        feedbackText = "";
        updateStatusUI();
      };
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
        hInput.type = "number";
        hInput.min = "1";
        hInput.max = "12";
        hInput.placeholder = "시";
        hInput.style.width = "64px";
        const mInput = document.createElement("input");
        mInput.type = "number";
        mInput.min = "0";
        mInput.max = "59";
        mInput.placeholder = "분";
        mInput.style.width = "64px";
        const readBtn = document.createElement("button");
        readBtn.type = "button";
        readBtn.className = "w-btn primary";
        readBtn.textContent = "시각 읽기 확인";
        readBtn.onclick = () => {
          const { h, m } = formatTime(totalMinutes);
          const ansH = Number(hInput.value);
          const ansM = Number(mInput.value || 0);
          if (ansH === h && ansM === m) {
            feedbackOk = true;
            feedbackText = `정답! ${h}시 ${m}분을 정확히 읽었어요.`;
          } else {
            feedbackOk = false;
            feedbackText = "짧은바늘이 막 지난 숫자와 긴바늘의 5분 색띠를 다시 확인해 보세요.";
          }
          updateStatusUI();
        };
        row3.appendChild(hInput);
        row3.appendChild(document.createTextNode("시 "));
        row3.appendChild(mInput);
        row3.appendChild(document.createTextNode("분 "));
        row3.appendChild(readBtn);
        host.appendChild(row3);
      }
    }

    p.mousePressed = () => {
      const dx = p.mouseX - p.width / 2;
      const dy = p.mouseY - p.height / 2;
      const dist = Math.hypot(dx, dy);
      if (dist > 15 && dist < 190) {
        draggingHand = dist > 95 ? "minute" : "hour";
      }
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
        const curMin = totalMinutes % 60;
        totalMinutes = newHour * 60 + curMin;
      }
      feedbackText = "";
      updateStatusUI();
    };

    p.mouseReleased = () => {
      draggingHand = null;
    };

    p.draw = () => {
      p.background("#F8FAFC");
      const cx = p.width / 2;
      const cy = p.height / 2;
      const r = 175;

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
        p.fill("#FFFFFF");
        p.noStroke();
        p.circle(0, 0, r * 1.92);
      }

      p.fill(255, 255, 255, showBands ? 215 : 255);
      p.stroke("#334155");
      p.strokeWeight(5);
      p.circle(0, 0, r * 1.56);

      for (let i = 0; i < 60; i++) {
        const ang = -p.HALF_PI + (i * p.TWO_PI) / 60;
        const isHour = i % 5 === 0;
        const inner = isHour ? r * 0.72 : r * 0.78;
        const outer = r * 0.84;
        p.stroke(isHour ? "#1E293B" : "#94A3B8");
        p.strokeWeight(isHour ? 3 : 1.5);
        p.line(
          Math.cos(ang) * inner,
          Math.sin(ang) * inner,
          Math.cos(ang) * outer,
          Math.sin(ang) * outer
        );
      }

      p.textAlign(p.CENTER, p.CENTER);
      p.noStroke();
      for (let h = 1; h <= 12; h++) {
        const ang = -p.HALF_PI + (h * p.TWO_PI) / 12;
        p.fill("#0F172A");
        p.textSize(20);
        p.textStyle(p.BOLD);
        p.text(String(h), Math.cos(ang) * (r * 0.58), Math.sin(ang) * (r * 0.58));

        if (showBands) {
          p.fill("#475569");
          p.textSize(12);
          p.textStyle(p.NORMAL);
          const minLabel = h === 12 ? "60(0)" : String(h * 5);
          p.text(minLabel, Math.cos(ang) * (r * 0.90), Math.sin(ang) * (r * 0.90));
        }
      }

      const norm = ((totalMinutes % 720) + 720) % 720;
      const mins = norm % 60;
      const hours = norm / 60;

      const hourAngle = -p.HALF_PI + ((gearCoupled ? hours : Math.floor(hours)) / 12) * p.TWO_PI;
      p.stroke("#EF4444");
      p.strokeWeight(9);
      p.strokeCap(p.ROUND);
      p.line(0, 0, Math.cos(hourAngle) * (r * 0.45), Math.sin(hourAngle) * (r * 0.45));

      const minAngle = -p.HALF_PI + (mins / 60) * p.TWO_PI;
      p.stroke("#2563EB");
      p.strokeWeight(5);
      p.line(0, 0, Math.cos(minAngle) * (r * 0.72), Math.sin(minAngle) * (r * 0.72));

      p.fill("#0F172A");
      p.noStroke();
      p.circle(0, 0, 14);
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

      p.fill("#FFFFFF");
      p.stroke("#334155");
      p.strokeWeight(2);
      p.circle(x, y - 8, r * 2);

      const hAng = -p.HALF_PI + (((h % 12) + m / 60) / 12) * p.TWO_PI;
      const mAng = -p.HALF_PI + (m / 60) * p.TWO_PI;
      p.stroke("#EF4444");
      p.strokeWeight(3);
      p.line(x, y - 8, x + Math.cos(hAng) * r * 0.5, y - 8 + Math.sin(hAng) * r * 0.5);
      p.stroke("#2563EB");
      p.strokeWeight(2);
      p.line(x, y - 8, x + Math.cos(mAng) * r * 0.78, y - 8 + Math.sin(mAng) * r * 0.78);

      p.fill("#0F172A");
      p.noStroke();
      p.textAlign(p.CENTER, p.CENTER);
      p.textSize(12);
      p.textStyle(p.BOLD);
      p.text(timeStr, x, y + r + 8);
    }

    function drawToken(token, x, y, size, isActiveSlot) {
      if (token === "?") {
        p.fill(isActiveSlot ? "#FDE68A" : "#FEF3C7");
        p.stroke(isActiveSlot ? "#2563EB" : "#F59E0B");
        p.strokeWeight(3);
        p.rectMode(p.CENTER);
        p.rect(x, y, size, size, 10);
        p.fill("#B45309");
        p.noStroke();
        p.textAlign(p.CENTER, p.CENTER);
        p.textSize(24);
        p.text("?", x, y);
        return;
      }

      if (config.pattern_type === "clock_sequence" && token.includes(":")) {
        drawMiniClock(token, x, y, size);
        return;
      }

      if (token.includes(":")) {
        const [shape, colorKey] = token.split(":");
        p.fill(SHAPE_COLORS[colorKey] || "#3B82F6");
        p.stroke("#1E293B");
        p.strokeWeight(2);
        if (shape === "circle") {
          p.circle(x, y, size * 0.85);
        } else if (shape === "square") {
          p.rectMode(p.CENTER);
          p.rect(x, y, size * 0.8, size * 0.8, 6);
        } else if (shape === "triangle") {
          const r = size * 0.45;
          p.triangle(x, y - r, x - r * 0.9, y + r * 0.75, x + r * 0.9, y + r * 0.75);
        } else {
          p.rectMode(p.CENTER);
          p.rect(x, y, size * 0.8, size * 0.55, 6);
        }
        return;
      }

      p.fill("#EFF6FF");
      p.stroke("#2563EB");
      p.strokeWeight(2);
      p.rectMode(p.CENTER);
      p.rect(x, y, size * 1.15, size * 0.85, 10);
      p.fill("#1E3A8A");
      p.noStroke();
      p.textAlign(p.CENTER, p.CENTER);
      p.textSize(18);
      p.textStyle(p.BOLD);
      p.text(token, x, y);
    }

    p.setup = () => {
      const canvas = p.createCanvas(520, 210);
      canvas.parent(containerId);
      buildPatternControls();
    };

    function evaluateSlots() {
      const fb = document.getElementById(`${containerId}-status`);
      const fbSpan = fb ? fb.querySelector("[data-feedback]") : null;
      if (!fbSpan || hiddenIndices.length === 0) return;

      const allFilled = hiddenIndices.every((idx) => selectedAnswers[idx] != null);
      if (!allFilled) {
        fbSpan.textContent = "빈칸을 모두 채운 뒤 규칙을 확인해 보세요.";
        fbSpan.style.color = "#475569";
        return;
      }
      const allCorrect = hiddenIndices.every((idx) => selectedAnswers[idx] === config.sequence[idx]);
      if (allCorrect) {
        fbSpan.textContent = "정답! 반복 마디와 변화 규칙을 정확히 찾았어요.";
        fbSpan.style.color = "#059669";
      } else {
        fbSpan.textContent = "규칙이 어떻게 반복·변화하는지 앞의 순서를 다시 살펴볼까요?";
        fbSpan.style.color = "#DC2626";
      }
    }

    function buildPatternControls() {
      const host = document.getElementById(`${containerId}-controls`);
      if (!host) return;
      host.innerHTML = "";

      if (hiddenIndices.length > 1) {
        const slotRow = document.createElement("div");
        slotRow.className = "widget-btn-row";
        hiddenIndices.forEach((slotIdx, order) => {
          const sBtn = document.createElement("button");
          sBtn.type = "button";
          sBtn.className = "w-btn secondary";
          sBtn.textContent = `빈칸 ${order + 1} 선택`;
          sBtn.onclick = () => { activeSlotIdx = slotIdx; };
          slotRow.appendChild(sBtn);
        });
        host.appendChild(slotRow);
      }

      const optRow = document.createElement("div");
      optRow.className = "widget-btn-row";
      const labelMap = {
        "circle:red": "빨강 ●",
        "square:blue": "파랑 ■",
        "triangle:yellow": "노랑 ▲",
        "circle:green": "초록 ●",
        "square:purple": "보라 ■"
      };
      (config.options || []).forEach((opt) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "w-btn";
        btn.textContent = labelMap[opt] || opt;
        btn.onclick = () => {
          if (activeSlotIdx != null) {
            selectedAnswers[activeSlotIdx] = opt;
            const nextUnfilled = hiddenIndices.find((idx) => selectedAnswers[idx] == null);
            if (nextUnfilled != null) activeSlotIdx = nextUnfilled;
          }
          evaluateSlots();
        };
        optRow.appendChild(btn);
      });
      host.appendChild(optRow);
    }

    p.draw = () => {
      p.background("#F8FAFC");
      const items = config.sequence || [];
      const n = Math.max(items.length, 1);
      const spacing = Math.min(88, (p.width - 40) / n);
      const startX = (p.width - spacing * (n - 1)) / 2;
      const cy = p.height / 2;

      items.forEach((item, idx) => {
        const x = startX + idx * spacing;
        const token = hiddenSet.has(idx) ? (selectedAnswers[idx] || "?") : item;
        drawToken(token, x, cy, Math.min(58, spacing * 0.76), idx === activeSlotIdx);
      });
    };
  });
}

window.initSlidePlayer = function initSlidePlayer(deckData) {
  let currentIdx = 0;
  let activeSketch = null;

  const titleEl = document.getElementById("slide-title");
  const phaseEl = document.getElementById("slide-phase");
  const counterEl = document.getElementById("slide-counter");
  const scriptEl = document.getElementById("slide-script");
  const bulletsEl = document.getElementById("slide-bullets");
  const widgetBox = document.getElementById("widget-panel");
  const canvasHost = document.getElementById("p5-canvas-host");
  const controlsHost = document.getElementById("p5-canvas-host-controls");
  const statusHost = document.getElementById("p5-canvas-host-status");

  function renderSlide(idx) {
    if (activeSketch) {
      activeSketch.remove();
      activeSketch = null;
    }
    const slide = deckData.slides[idx];
    titleEl.textContent = slide.title;
    phaseEl.textContent = slide.phase;
    counterEl.textContent = `${idx + 1} / ${deckData.slides.length}`;
    scriptEl.textContent = slide.teacher_script;

    bulletsEl.innerHTML = "";
    (slide.bullet_points || []).forEach((b) => {
      const li = document.createElement("li");
      li.textContent = b;
      bulletsEl.appendChild(li);
    });

    canvasHost.innerHTML = "";
    controlsHost.innerHTML = "";
    const isClock = slide.p5_widget && slide.p5_widget.widget_type === "clock";
    statusHost.innerHTML = isClock
      ? '<span data-digital class="digital-pill"></span><span data-feedback class="feedback-msg"></span>'
      : '<span data-feedback class="feedback-msg"></span>';

    if (slide.p5_widget) {
      widgetBox.style.display = "flex";
      if (slide.p5_widget.widget_type === "clock") {
        activeSketch = createClockSketch("p5-canvas-host", slide.p5_widget);
      } else if (slide.p5_widget.widget_type === "pattern") {
        activeSketch = createPatternSketch("p5-canvas-host", slide.p5_widget);
      }
    } else {
      widgetBox.style.display = "none";
    }
  }

  document.getElementById("prev-slide").onclick = () => {
    if (currentIdx > 0) {
      currentIdx -= 1;
      renderSlide(currentIdx);
    }
  };
  document.getElementById("next-slide").onclick = () => {
    if (currentIdx < deckData.slides.length - 1) {
      currentIdx += 1;
      renderSlide(currentIdx);
    }
  };

  renderSlide(0);
};
