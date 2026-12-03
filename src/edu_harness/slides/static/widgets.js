/**
 * p5.js Interactive Manipulative Widgets for Elementary Math (Grades 1-2)
 * - ClockWidget: 1:12 gear-coupled hour & minute hands, 5-min color bands,
 *   digital clock hide/reveal, drag or button step controls, mission check.
 * - PatternWidget: shape/color, number, and clock sequence rule explorer.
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

      if (config.interactive_mode === "set_time" && config.target_hour != null) {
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
        row2.appendChild(checkBtn);
      }

      host.appendChild(row2);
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

      // Optional 5-minute color bands (Concrete-to-Iconic scaffolding)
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

      // Inner white clock face for crisp numbers
      p.fill(255, 255, 255, showBands ? 215 : 255);
      p.stroke("#334155");
      p.strokeWeight(5);
      p.circle(0, 0, r * 1.56);

      // 60 minute ticks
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

      // Hour numbers (1-12) and outer 5-min scaffolding labels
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

      // Hour hand (short, red) — 1:12 gear ratio when coupled
      const hourAngle = -p.HALF_PI + ((gearCoupled ? hours : Math.floor(hours)) / 12) * p.TWO_PI;
      p.stroke("#EF4444");
      p.strokeWeight(9);
      p.strokeCap(p.ROUND);
      p.line(0, 0, Math.cos(hourAngle) * (r * 0.45), Math.sin(hourAngle) * (r * 0.45));

      // Minute hand (long, blue)
      const minAngle = -p.HALF_PI + (mins / 60) * p.TWO_PI;
      p.stroke("#2563EB");
      p.strokeWeight(5);
      p.line(0, 0, Math.cos(minAngle) * (r * 0.72), Math.sin(minAngle) * (r * 0.72));

      // Center pin
      p.fill("#0F172A");
      p.noStroke();
      p.circle(0, 0, 14);
      p.pop();
    };
  });
}

function createPatternSketch(containerId, config) {
  return new p5((p) => {
    let selectedAnswer = null;
    const hiddenSet = new Set(config.hidden_indices || []);

    function drawToken(token, x, y, size) {
      if (token === "?") {
        p.fill("#FEF3C7");
        p.stroke("#F59E0B");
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
      const canvas = p.createCanvas(520, 200);
      canvas.parent(containerId);
      buildPatternControls();
    };

    function buildPatternControls() {
      const host = document.getElementById(`${containerId}-controls`);
      const fb = document.getElementById(`${containerId}-status`);
      if (!host) return;
      host.innerHTML = "";
      (config.options || []).forEach((opt) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "w-btn";
        btn.textContent = opt;
        btn.onclick = () => {
          selectedAnswer = opt;
          const firstHidden = (config.hidden_indices || [])[0];
          const expected = firstHidden != null ? config.sequence[firstHidden] : null;
          if (fb) {
            const fbSpan = fb.querySelector("[data-feedback]");
            if (fbSpan) {
              if (expected && opt === expected) {
                fbSpan.textContent = "정답! 규칙 마디를 잘 찾았어요.";
                fbSpan.style.color = "#059669";
              } else {
                fbSpan.textContent = "규칙이 어떻게 반복되는지 앞의 순서를 다시 살펴볼까요?";
                fbSpan.style.color = "#DC2626";
              }
            }
          }
        };
        host.appendChild(btn);
      });
    }

    p.draw = () => {
      p.background("#F8FAFC");
      const items = config.sequence || [];
      const n = Math.max(items.length, 1);
      const spacing = Math.min(82, (p.width - 40) / n);
      const startX = (p.width - spacing * (n - 1)) / 2;
      const cy = p.height / 2;

      items.forEach((item, idx) => {
        const x = startX + idx * spacing;
        const token = hiddenSet.has(idx) ? (selectedAnswer || "?") : item;
        drawToken(token, x, cy, Math.min(54, spacing * 0.72));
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
    statusHost.innerHTML = '<span data-digital class="digital-pill"></span><span data-feedback class="feedback-msg"></span>';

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
