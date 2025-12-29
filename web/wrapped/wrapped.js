/**
 * GitLab Wrapped - Slides Experience
 */

class WrappedSlides {
  constructor() {
    this.currentIndex = 0;
    this.slides = [];
    this.story = null;
    this.metrics = null;

    this.container = document.getElementById("slidesContainer");
    this.prevBtn = document.getElementById("prevBtn");
    this.nextBtn = document.getElementById("nextBtn");
    this.currentSlideEl = document.getElementById("currentSlide");
    this.totalSlidesEl = document.getElementById("totalSlides");
    this.progressSegments = document.getElementById("progressSegments");

    this.init();
  }

  init() {
    // Load data from sessionStorage
    const storyData = sessionStorage.getItem("gitlab_story");
    const metricsData = sessionStorage.getItem("gitlab_metrics");

    if (storyData && metricsData) {
      this.story = JSON.parse(storyData);
      this.metrics = JSON.parse(metricsData);
      this.renderSlides();
    } else {
      // Use demo data if no real data
      this.loadDemoData();
    }

    // Event listeners
    this.prevBtn.addEventListener("click", () => this.prev());
    this.nextBtn.addEventListener("click", () => this.next());

    // Keyboard navigation
    document.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight" || e.key === " ") {
        e.preventDefault();
        this.next();
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        this.prev();
      }
    });

    // Touch swipe
    let touchStartX = 0;
    this.container.addEventListener("touchstart", (e) => {
      touchStartX = e.touches[0].clientX;
    });

    this.container.addEventListener("touchend", (e) => {
      const touchEndX = e.changedTouches[0].clientX;
      const diff = touchStartX - touchEndX;

      if (Math.abs(diff) > 50) {
        if (diff > 0) this.next();
        else this.prev();
      }
    });
  }

  loadDemoData() {
    // Demo data for preview
    // Mock user for demo
    sessionStorage.setItem(
      "gitlab_user",
      JSON.stringify({
        name: "Demo User",
        avatar_url:
          "https://gitlab.com/uploads/-/system/user/avatar/1/avatar.png", // Generic avatar
        username: "demouser",
      })
    );

    this.story = {
      year: 2025,
      slides: [
        {
          id: "welcome",
          type: "intro",
          title: "Tu 2025 en GitLab",
          subtitle: "Vamos a ver qué lograste este año...",
        },
        {
          id: "commits",
          type: "stat",
          title: "Commits",
          value: 847,
          description: "Escribiste 52,341 líneas de código",
          subtext: "y eliminaste 18,293 líneas",
          emoji: "📝",
        },
        {
          id: "peak_day",
          type: "highlight",
          title: "Tu día más productivo",
          value: "15 de Marzo",
          description: "47 commits en un solo día!",
          emoji: "🔥",
        },
        {
          id: "best_day",
          type: "chart",
          title: "Los Miércoles son tu día",
          description: "Tu día más activo de la semana",
          data: {
            Monday: 120,
            Tuesday: 145,
            Wednesday: 168,
            Thursday: 156,
            Friday: 134,
            Saturday: 48,
            Sunday: 76,
          },
          chart_type: "bar",
          emoji: "📅",
        },
        {
          id: "mrs",
          type: "stat",
          title: "Merge Requests",
          value: 156,
          description: "De 189 MRs creados",
          emoji: "🔀",
        },
        {
          id: "project",
          type: "highlight",
          title: "Tu proyecto favorito",
          value: "awesome-api",
          description: "234 commits",
          subtext: "Contribuiste a 15 proyectos este año",
          emoji: "📁",
        },
        {
          id: "streak",
          type: "achievement",
          title: "Racha de commits",
          value: "23 días",
          description: "Tu racha más larga de commits consecutivos",
          emoji: "🔥",
        },
        {
          id: "night_owl",
          type: "achievement",
          title: "Night Owl",
          value: "127 commits",
          description: "Commits entre las 22:00 y las 06:00",
          emoji: "🦉",
        },
        {
          id: "summary",
          type: "summary",
          title: "Eso fue tu 2025",
          stats: [
            { label: "Commits", value: 847 },
            { label: "MRs Merged", value: 156 },
            { label: "Proyectos", value: 15 },
            { label: "Líneas escritas", value: 52341 },
          ],
          footer: "¡Sigue así! 🚀",
        },
      ],
    };

    this.renderSlides();
  }

  renderSlides() {
    if (!this.story || !this.story.slides) return;

    // Create slides
    this.story.slides.forEach((slide, index) => {
      const slideEl = this.createSlide(slide, index);
      this.container.appendChild(slideEl);
      this.slides.push(slideEl);
    });

    // Create progress segments
    this.story.slides.forEach((_, index) => {
      const segment = document.createElement("div");
      segment.className = "progress-segment";
      if (index === 0) segment.classList.add("active");
      this.progressSegments.appendChild(segment);
    });

    // Update counter
    this.totalSlidesEl.textContent = this.story.slides.length;

    // Show first slide
    this.showSlide(0);
  }

  createSlide(data, index) {
    const slide = document.createElement("div");
    slide.className = `slide ${data.type}`;
    slide.dataset.index = index;

    let content = "";

    switch (data.type) {
      case "intro":
        content = `
                    <h1 class="slide-title animate-fade-in">${data.title}</h1>
                    <p class="slide-subtitle animate-fade-in">${data.subtitle}</p>
                `;
        break;

      case "stat":
        content = `
                    ${
                      data.emoji
                        ? `<div class="slide-emoji">${data.emoji}</div>`
                        : ""
                    }
                    <h2 class="slide-title animate-fade-in">${data.title}</h2>
                    <div class="slide-value animate-count-up">${this.formatNumber(
                      data.value
                    )}</div>
                    <p class="slide-description animate-fade-in">${
                      data.description
                    }</p>
                    ${
                      data.subtext
                        ? `<p class="slide-subtext animate-fade-in">${data.subtext}</p>`
                        : ""
                    }
                `;
        break;

      case "highlight":
        content = `
                    ${
                      data.emoji
                        ? `<div class="slide-emoji">${data.emoji}</div>`
                        : ""
                    }
                    <h2 class="slide-title animate-fade-in">${data.title}</h2>
                    <div class="slide-value text-value animate-zoom-in">${
                      data.value
                    }</div>
                    <p class="slide-description animate-fade-in">${
                      data.description
                    }</p>
                    ${
                      data.subtext
                        ? `<p class="slide-subtext animate-fade-in">${data.subtext}</p>`
                        : ""
                    }
                `;
        break;

      case "achievement":
        content = `
                    ${
                      data.emoji
                        ? `<div class="slide-emoji">${data.emoji}</div>`
                        : ""
                    }
                    <h2 class="slide-title animate-fade-in">${data.title}</h2>
                    <div class="slide-value text-value animate-zoom-in">${
                      data.value
                    }</div>
                    <p class="slide-description animate-fade-in">${
                      data.description
                    }</p>
                `;
        break;

      case "chart":
        content = `
                    ${
                      data.emoji
                        ? `<div class="slide-emoji">${data.emoji}</div>`
                        : ""
                    }
                    <h2 class="slide-title animate-fade-in">${data.title}</h2>
                    <p class="slide-description animate-fade-in">${
                      data.description
                    }</p>
                    <div class="slide-chart">
                        <canvas id="chart-${index}"></canvas>
                    </div>
                `;
        break;

      case "summary":
        const statsHtml = data.stats
          .map(
            (s) => `
                    <div class="summary-item">
                        <div class="summary-value">${this.formatNumber(
                          s.value
                        )}</div>
                        <div class="summary-label">${s.label}</div>
                    </div>
                `
          )
          .join("");

        // User profile info
        const user = JSON.parse(sessionStorage.getItem("gitlab_user") || "{}");
        const userName = user.name || "Developer";
        const userAvatar = user.avatar_url;

        const userHtml = userAvatar
          ? `
                    <div class="user-profile animate-fade-in">
                        <img src="${userAvatar}" alt="${userName}" class="user-avatar" crossorigin="anonymous">
                        <h3 class="user-name">${userName}</h3>
                    </div>
                `
          : "";

        content = `
                    <div class="summary-content" id="summary-capture">
                        <h2 class="slide-title animate-fade-in">${data.title}</h2>
                        ${userHtml}
                        <div class="summary-grid animate-fade-in">${statsHtml}</div>
                        <p class="slide-footer animate-fade-in">${data.footer}</p>
                    </div>
                    <button id="downloadBtn" class="download-btn animate-fade-in">
                        <span>📸</span> Descargar
                    </button>
                `;
        break;

      default:
        content = `
                    <h2 class="slide-title">${data.title || ""}</h2>
                    <p class="slide-description">${data.description || ""}</p>
                `;
    }

    slide.innerHTML = content;

    // Attach events
    if (data.type === "summary") {
      const btn = slide.querySelector("#downloadBtn");
      if (btn) {
        btn.addEventListener("click", () => this.downloadSummary(slide));
      }
    }

    return slide;
  }

  showSlide(index) {
    if (index < 0 || index >= this.slides.length) return;

    // Update slides visibility
    this.slides.forEach((slide, i) => {
      slide.classList.remove("active", "prev");
      if (i === index) {
        slide.classList.add("active");
      } else if (i < index) {
        slide.classList.add("prev");
      }
    });

    // Update progress
    const segments =
      this.progressSegments.querySelectorAll(".progress-segment");
    segments.forEach((seg, i) => {
      seg.classList.remove("active", "completed");
      if (i < index) seg.classList.add("completed");
      if (i === index) seg.classList.add("active");
    });

    // Update counter
    this.currentSlideEl.textContent = index + 1;
    this.currentIndex = index;

    // Update buttons
    this.prevBtn.disabled = index === 0;
    this.nextBtn.disabled = index === this.slides.length - 1;

    // Render chart if needed
    const slideData = this.story.slides[index];
    if (slideData.type === "chart" && slideData.data) {
      setTimeout(() => this.renderChart(index, slideData), 300);
    }
  }

  renderChart(index, data) {
    const canvas = document.getElementById(`chart-${index}`);
    if (!canvas || canvas.chart) return;

    const ctx = canvas.getContext("2d");
    const chart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: Object.keys(data.data),
        datasets: [
          {
            data: Object.values(data.data),
            backgroundColor: "rgba(255, 255, 255, 0.8)",
            borderRadius: 8,
            borderSkipped: false,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
        },
        scales: {
          x: {
            grid: { display: false },
            ticks: { color: "rgba(255, 255, 255, 0.8)" },
          },
          y: {
            grid: { color: "rgba(255, 255, 255, 0.1)" },
            ticks: { color: "rgba(255, 255, 255, 0.8)" },
          },
        },
      },
    });

    canvas.chart = chart;
  }

  next() {
    if (this.currentIndex < this.slides.length - 1) {
      this.showSlide(this.currentIndex + 1);
    }
  }

  prev() {
    if (this.currentIndex > 0) {
      this.showSlide(this.currentIndex - 1);
    }
  }

  formatNumber(num) {
    if (typeof num !== "number") return num;
    if (num >= 1000000) return (num / 1000000).toFixed(1) + "M";
    if (num >= 1000) return (num / 1000).toFixed(1) + "K";
    return num.toLocaleString();
  }

  async downloadSummary(slide) {
    const btn = slide.querySelector("#downloadBtn");
    const content = slide.querySelector("#summary-capture");

    // Add capturing class to adjust styles for export if needed
    slide.classList.add("capturing");
    btn.style.display = "none";

    try {
      // Need to capture the background too, which is on the slide itself
      // but we can just capture the content with transparent bg and rely on the image format
      // However, the gradient is nice. Let's try to capture the 'content' div but maybe style it to look like a card?
      // Or better: capture the slide element itself but hide the commands.

      const canvas = await html2canvas(slide, {
        scale: 2,
        useCORS: true,
        allowTaint: true,
        backgroundColor: null, // keep transparency/gradients
        ignoreElements: (element) => {
          return (
            element.id === "downloadBtn" ||
            element.classList.contains("wrapped-nav") ||
            element.classList.contains("home-btn") ||
            element.classList.contains("story-progress")
          );
        },
      });

      const link = document.createElement("a");
      link.download = `gitlab-wrapped-${this.story.year}.png`;
      link.href = canvas.toDataURL("image/png");
      link.click();
    } catch (err) {
      console.error("Error generating image:", err);
      alert(
        "No se pudo generar la imagen. Intenta tomar una captura de pantalla."
      );
    } finally {
      slide.classList.remove("capturing");
      btn.style.display = "";
    }
  }
}

// Initialize
document.addEventListener("DOMContentLoaded", () => {
  new WrappedSlides();
});
