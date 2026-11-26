(() => {
  const guides = JSON.parse(document.getElementById('guides-data').textContent || '{}');
  const overview = JSON.parse(document.getElementById('overview-data').textContent || '{}');

  // Elements: Navigation
  const navTabs = document.querySelectorAll('.nav-tab');
  const tabPanels = {
    classifier: document.getElementById('view-classifier'),
    guides: document.getElementById('view-guides'),
    insights: document.getElementById('view-insights'),
  };

  // Elements: Classifier input
  const form = document.getElementById('form');
  const input = document.getElementById('image');
  const dropzone = document.getElementById('dropzone');
  const fileLabel = document.getElementById('fileLabel');
  const previewWrap = document.getElementById('previewWrap');
  const preview = document.getElementById('preview');
  const fileMeta = document.getElementById('fileMeta');
  const submitBtn = document.getElementById('submit');
  const submitLabel = document.getElementById('submitLabel');
  const clearBtn = document.getElementById('clearBtn');
  const statusEl = document.getElementById('status');

  // Elements: Camera
  const cameraBtn = document.getElementById('cameraBtn');
  const cameraPanel = document.getElementById('cameraPanel');
  const cameraVideo = document.getElementById('cameraVideo');
  const captureBtn = document.getElementById('captureBtn');
  const closeCameraBtn = document.getElementById('closeCameraBtn');

  // Elements: Result states
  const emptyState = document.getElementById('emptyState');
  const loadingState = document.getElementById('loadingState');
  const resultCard = document.getElementById('result');
  const altBanner = document.getElementById('altBanner');
  const altBannerName = document.getElementById('altBannerName');
  const resetTopPredBtn = document.getElementById('resetTopPredBtn');
  const streamBanner = document.getElementById('streamBanner');
  const streamBadge = document.getElementById('streamBadge');
  const recyclabilityBadge = document.getElementById('recyclabilityBadge');
  const binHint = document.getElementById('binHint');
  const categoryEl = document.getElementById('category');
  const confidenceLabel = document.getElementById('confidenceLabel');
  const confidenceEl = document.getElementById('confidence');
  const barEl = document.getElementById('bar');
  const confidenceAlert = document.getElementById('confidenceAlert');
  const recommendationEl = document.getElementById('recommendation');
  const prepStepsEl = document.getElementById('prepSteps');
  const dosListEl = document.getElementById('dosList');
  const dontsListEl = document.getElementById('dontsList');
  const reuseBox = document.getElementById('reuseBox');
  const reuseTipEl = document.getElementById('reuseTip');
  const impactBox = document.getElementById('impactBox');
  const impactTextEl = document.getElementById('impactText');
  const alternativesEl = document.getElementById('alternatives');

  // Elements: Session History
  const historyCard = document.getElementById('historyCard');
  const historyList = document.getElementById('historyList');
  const clearHistoryBtn = document.getElementById('clearHistoryBtn');

  // Elements: Directory & Modal
  const guideSearch = document.getElementById('guideSearch');
  const streamFilters = document.getElementById('streamFilters');
  const guideGrid = document.getElementById('guideGrid');
  const guideEmpty = document.getElementById('guideEmpty');
  const guideModal = document.getElementById('guideModal');
  const modalStreamBadge = document.getElementById('modalStreamBadge');
  const modalTitle = document.getElementById('modalTitle');
  const modalBody = document.getElementById('modalBody');
  const closeModalBtn = document.getElementById('closeModalBtn');

  // Elements: Insights
  const f1Chart = document.getElementById('f1Chart');

  let selectedFile = null;
  let activePreviewUrl = null;
  let cameraStream = null;
  let lastPrediction = null;
  let activeStreamFilter = 'all';
  const sessionHistory = [];

  const STREAM_CLASSES = [
    'is-recyclable',
    'is-compost',
    'is-reuse',
    'is-hazardous',
    'is-check_local',
    'is-residual',
  ];

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function formatBytes(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  function setError(message) {
    if (!message) {
      statusEl.textContent = '';
      statusEl.hidden = true;
      return;
    }
    statusEl.textContent = message;
    statusEl.hidden = false;
  }

  function switchTab(target) {
    navTabs.forEach((tab) => {
      const active = tab.dataset.tab === target;
      tab.classList.toggle('is-active', active);
      tab.setAttribute('aria-selected', String(active));
    });
    Object.entries(tabPanels).forEach(([key, panel]) => {
      const active = key === target;
      panel.hidden = !active;
      panel.classList.toggle('is-active', active);
    });
  }

  navTabs.forEach((tab) => {
    tab.addEventListener('click', () => switchTab(tab.dataset.tab));
  });

  function stopCamera() {
    if (cameraStream) {
      cameraStream.getTracks().forEach((track) => track.stop());
      cameraStream = null;
    }
    cameraVideo.srcObject = null;
    cameraPanel.hidden = true;
  }

  function clearImageSelection() {
    selectedFile = null;
    input.value = '';
    if (activePreviewUrl) {
      URL.revokeObjectURL(activePreviewUrl);
      activePreviewUrl = null;
    }
    preview.src = '';
    previewWrap.hidden = true;
    clearBtn.hidden = true;
    submitBtn.disabled = true;
    fileLabel.textContent = 'Drop an image here or click to browse';
    fileMeta.textContent = '';
    setError('');
    resultCard.hidden = true;
    loadingState.hidden = true;
    emptyState.hidden = false;
  }

  function applySelectedFile(file) {
    if (!file) return;
    if (!file.type.startsWith('image/')) {
      setError('Please select a valid image file (JPG, PNG, or WebP).');
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      setError('Image exceeds the 10 MB maximum upload limit.');
      return;
    }

    stopCamera();
    setError('');
    selectedFile = file;

    if (activePreviewUrl) URL.revokeObjectURL(activePreviewUrl);
    activePreviewUrl = URL.createObjectURL(file);

    preview.onload = () => {
      fileMeta.innerHTML = '';
      const nameSpan = document.createElement('span');
      nameSpan.textContent = file.name;
      const infoSpan = document.createElement('span');
      infoSpan.textContent = `${preview.naturalWidth}×${preview.naturalHeight} · ${formatBytes(file.size)}`;
      fileMeta.append(nameSpan, infoSpan);
    };
    preview.src = activePreviewUrl;
    previewWrap.hidden = false;
    clearBtn.hidden = false;
    submitBtn.disabled = false;
    fileLabel.textContent = file.name;

    resultCard.hidden = true;
    loadingState.hidden = true;
    emptyState.hidden = false;
  }

  input.addEventListener('change', () => {
    if (input.files && input.files[0]) {
      applySelectedFile(input.files[0]);
    }
  });

  clearBtn.addEventListener('click', clearImageSelection);

  // Drag & drop support
  ['dragenter', 'dragover'].forEach((evt) => {
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.add('is-dragover');
    });
  });

  ['dragleave', 'drop'].forEach((evt) => {
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.remove('is-dragover');
    });
  });

  dropzone.addEventListener('drop', (e) => {
    const file = e.dataTransfer?.files?.[0];
    if (file) applySelectedFile(file);
  });

  dropzone.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      input.click();
    }
  });

  // Clipboard paste support
  document.addEventListener('paste', (e) => {
    const items = e.clipboardData?.items;
    if (!items) return;
    for (const item of items) {
      if (item.type.startsWith('image/')) {
        const blob = item.getAsFile();
        if (blob) {
          const file = new File([blob], `pasted-waste-${Date.now()}.png`, { type: blob.type });
          applySelectedFile(file);
          switchTab('classifier');
          break;
        }
      }
    }
  });

  // Camera capture support
  cameraBtn.addEventListener('click', async () => {
    setError('');
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setError('Camera access is unavailable in this browser or context.');
      return;
    }
    try {
      cameraStream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'environment' },
        audio: false,
      });
      cameraVideo.srcObject = cameraStream;
      cameraPanel.hidden = false;
    } catch {
      setError('Unable to access camera. Please check browser permissions or upload a photo.');
    }
  });

  closeCameraBtn.addEventListener('click', stopCamera);

  captureBtn.addEventListener('click', () => {
    if (!cameraVideo.videoWidth) return;
    const canvas = document.createElement('canvas');
    canvas.width = cameraVideo.videoWidth;
    canvas.height = cameraVideo.videoHeight;
    canvas.getContext('2d').drawImage(cameraVideo, 0, 0);
    canvas.toBlob(
      (blob) => {
        if (!blob) return;
        const captured = new File([blob], `camera-capture-${Date.now()}.jpg`, { type: 'image/jpeg' });
        applySelectedFile(captured);
      },
      'image/jpeg',
      0.92
    );
  });

  function applyStreamStyle(el, streamType) {
    STREAM_CLASSES.forEach((cls) => el.classList.remove(cls));
    el.classList.add(`is-${streamType || 'check_local'}`);
  }

  function renderGuideContent(guide) {
    applyStreamStyle(streamBanner, guide.stream_type);
    applyStreamStyle(streamBadge, guide.stream_type);
    streamBadge.textContent = guide.stream || 'Waste Stream';
    recyclabilityBadge.textContent = guide.recyclability || '';
    binHint.textContent = guide.bin_hint || 'Check local municipal rules';
    recommendationEl.textContent = guide.summary || '';

    prepStepsEl.innerHTML = '';
    (guide.prep_steps || []).forEach((step) => {
      const li = document.createElement('li');
      li.textContent = step;
      prepStepsEl.appendChild(li);
    });

    dosListEl.innerHTML = '';
    (guide.dos || []).forEach((item) => {
      const li = document.createElement('li');
      li.textContent = item;
      dosListEl.appendChild(li);
    });

    dontsListEl.innerHTML = '';
    (guide.donts || []).forEach((item) => {
      const li = document.createElement('li');
      li.textContent = item;
      dontsListEl.appendChild(li);
    });

    if (guide.reuse_tip) {
      reuseTipEl.textContent = guide.reuse_tip;
      reuseBox.hidden = false;
    } else {
      reuseBox.hidden = true;
    }

    if (guide.impact) {
      impactTextEl.textContent = guide.impact;
      impactBox.hidden = false;
    } else {
      impactBox.hidden = true;
    }
  }

  function renderPrediction(data, activeGuideKey = null) {
    lastPrediction = data;
    const viewedKey = activeGuideKey || data.class_key;
    const isAlt = viewedKey !== data.class_key;
    const guide = (isAlt ? guides[viewedKey] : data.guide) || data.guide || guides[viewedKey];

    if (isAlt && guide) {
      altBannerName.textContent = guide.title || viewedKey.replace(/-/g, ' ');
      altBanner.hidden = false;
    } else {
      altBanner.hidden = true;
    }

    categoryEl.textContent = data.category;
    confidenceEl.textContent = `${data.confidence.toFixed(1)}%`;

    confidenceLabel.className = 'confidence-tag';
    if (data.confidence_level === 'high') {
      confidenceLabel.textContent = 'High Confidence';
      confidenceLabel.classList.add('is-high');
    } else if (data.confidence_level === 'medium') {
      confidenceLabel.textContent = 'Moderate Confidence';
      confidenceLabel.classList.add('is-medium');
    } else {
      confidenceLabel.textContent = 'Low Confidence';
      confidenceLabel.classList.add('is-low');
    }

    confidenceAlert.hidden = data.confidence >= 65;

    barEl.style.width = '0%';
    requestAnimationFrame(() => {
      barEl.style.width = `${Math.min(100, Math.max(0, data.confidence))}%`;
    });

    if (guide) renderGuideContent(guide);

    alternativesEl.innerHTML = '';
    (data.top_predictions || []).forEach((cand) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'candidate-btn';
      if (cand.class_key === viewedKey) btn.classList.add('is-selected');
      btn.innerHTML = `
        <div class="candidate-top">
          <div>
            <span class="candidate-name">${cand.category}</span>
            <span class="candidate-stream">${cand.stream}</span>
          </div>
          <span class="candidate-pct">${cand.confidence.toFixed(1)}%</span>
        </div>
        <div class="candidate-bar"><span style="width:${Math.min(100, cand.confidence)}%"></span></div>
      `;
      btn.addEventListener('click', () => {
        renderPrediction(data, cand.class_key);
      });
      alternativesEl.appendChild(btn);
    });

    emptyState.hidden = true;
    loadingState.hidden = true;
    resultCard.hidden = false;
  }

  resetTopPredBtn.addEventListener('click', () => {
    if (lastPrediction) renderPrediction(lastPrediction, lastPrediction.class_key);
  });

  function pushSessionHistory(data, thumbUrl) {
    sessionHistory.unshift({
      category: data.category,
      confidence: data.confidence,
      thumbUrl,
      payload: data,
    });
    if (sessionHistory.length > 6) sessionHistory.pop();
    renderHistory();
  }

  function renderHistory() {
    if (sessionHistory.length === 0) {
      historyCard.hidden = true;
      return;
    }
    historyCard.hidden = false;
    historyList.innerHTML = '';
    sessionHistory.forEach((entry) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'history-item';
      btn.innerHTML = `
        <img src="${entry.thumbUrl}" alt="${entry.category}">
        <div class="history-item-meta">
          <strong>${entry.category}</strong>
          <span>${entry.confidence.toFixed(1)}%</span>
        </div>
      `;
      btn.addEventListener('click', () => {
        preview.src = entry.thumbUrl;
        previewWrap.hidden = false;
        renderPrediction(entry.payload);
      });
      historyList.appendChild(btn);
    });
  }

  clearHistoryBtn.addEventListener('click', () => {
    sessionHistory.length = 0;
    renderHistory();
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!selectedFile) {
      setError('Please choose or capture an image first.');
      return;
    }

    setError('');
    submitBtn.disabled = true;
    submitBtn.classList.add('is-loading');
    submitLabel.textContent = 'Analyzing Image…';
    emptyState.hidden = true;
    resultCard.hidden = true;
    loadingState.hidden = false;

    try {
      const formData = new FormData();
      formData.append('image', selectedFile);

      const response = await fetch('/predict', {
        method: 'POST',
        body: formData,
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || 'Prediction failed.');
      }

      renderPrediction(data);

      // Snapshot thumbnail data URL so history survives URL revocation
      const thumbCanvas = document.createElement('canvas');
      thumbCanvas.width = 96;
      thumbCanvas.height = 96;
      const ctx = thumbCanvas.getContext('2d');
      ctx.drawImage(preview, 0, 0, 96, 96);
      pushSessionHistory(data, thumbCanvas.toDataURL('image/jpeg', 0.75));
    } catch (err) {
      loadingState.hidden = true;
      emptyState.hidden = false;
      setError(err.message || 'Could not classify the image.');
    } finally {
      submitBtn.disabled = !selectedFile;
      submitBtn.classList.remove('is-loading');
      submitLabel.textContent = 'Classify Waste Item';
    }
  });

  // RECYCLING GUIDE DIRECTORY
  function openGuideModal(key) {
    const guide = guides[key];
    if (!guide) return;
    applyStreamStyle(modalStreamBadge, guide.stream_type);
    modalStreamBadge.textContent = guide.stream;
    modalTitle.textContent = guide.title;

    const stepsHtml = (guide.prep_steps || []).map((s) => `<li>${s}</li>`).join('');
    const dosHtml = (guide.dos || []).map((d) => `<li>${d}</li>`).join('');
    const dontsHtml = (guide.donts || []).map((d) => `<li>${d}</li>`).join('');

    modalBody.innerHTML = `
      <div class="stream-banner is-${guide.stream_type}">
        <div class="stream-banner-main">
          <strong>${guide.recyclability}</strong>
        </div>
        <div class="bin-hint-row">
          <span class="bin-label">Recommended Destination:</span>
          <strong>${guide.bin_hint}</strong>
        </div>
      </div>
      <p class="recommendation-lead">${guide.summary}</p>
      <div class="guide-section">
        <h3>Preparation Steps</h3>
        <ol class="prep-steps">${stepsHtml}</ol>
      </div>
      <div class="dos-donts-grid">
        <div class="dd-box dd-do"><h4>Do</h4><ul>${dosHtml}</ul></div>
        <div class="dd-box dd-dont"><h4>Avoid</h4><ul>${dontsHtml}</ul></div>
      </div>
      <div class="extra-insights-grid">
        <div class="insight-callout"><span class="callout-label">Reuse &amp; Reduction Idea</span><p>${guide.reuse_tip}</p></div>
        <div class="insight-callout"><span class="callout-label">Environmental Impact</span><p>${guide.impact}</p></div>
      </div>
    `;
    guideModal.hidden = false;
  }

  function closeGuideModal() {
    guideModal.hidden = true;
  }

  closeModalBtn.addEventListener('click', closeGuideModal);
  guideModal.addEventListener('click', (e) => {
    if (e.target === guideModal) closeGuideModal();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !guideModal.hidden) closeGuideModal();
  });

  function renderDirectory() {
    const query = (guideSearch.value || '').trim().toLowerCase();
    const entries = Object.entries(guides).filter(([key, guide]) => {
      if (activeStreamFilter !== 'all' && guide.stream_type !== activeStreamFilter) return false;
      if (!query) return true;
      const haystack = [
        key,
        guide.title,
        guide.stream,
        guide.bin_hint,
        guide.summary,
        ...(guide.dos || []),
        ...(guide.donts || []),
      ]
        .join(' ')
        .toLowerCase();
      return haystack.includes(query);
    });

    guideGrid.innerHTML = '';
    guideEmpty.hidden = entries.length > 0;

    entries.forEach(([key, guide]) => {
      const card = document.createElement('article');
      card.className = 'guide-card';
      card.tabIndex = 0;
      card.innerHTML = `
        <div class="guide-card-top">
          <span class="stream-badge is-${guide.stream_type}">${guide.stream}</span>
        </div>
        <h3>${guide.title}</h3>
        <p>${guide.summary}</p>
        <div class="guide-card-foot">
          <span>${guide.bin_hint}</span>
          <span>View steps →</span>
        </div>
      `;
      card.addEventListener('click', () => openGuideModal(key));
      card.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          openGuideModal(key);
        }
      });
      guideGrid.appendChild(card);
    });
  }

  guideSearch.addEventListener('input', renderDirectory);
  streamFilters.querySelectorAll('.filter-pill').forEach((pill) => {
    pill.addEventListener('click', () => {
      activeStreamFilter = pill.dataset.filter;
      streamFilters.querySelectorAll('.filter-pill').forEach((p) => p.classList.remove('is-active'));
      pill.classList.add('is-active');
      renderDirectory();
    });
  });

  // MODEL INSIGHTS F1 CHART
  function renderF1Chart() {
    const scores = overview.per_class_f1 || {};
    const entries = Object.entries(scores).sort((a, b) => b[1] - a[1]);
    if (entries.length === 0) {
      f1Chart.innerHTML = '<p class="muted">Run <code>python train.py</code> to generate per-class evaluation metrics.</p>';
      return;
    }
    f1Chart.innerHTML = '';
    entries.forEach(([key, f1]) => {
      const row = document.createElement('div');
      row.className = 'f1-row';
      row.innerHTML = `
        <span class="f1-label">${key.replace(/-/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())}</span>
        <div class="f1-track"><span class="f1-fill" style="width:${f1}%"></span></div>
        <span class="f1-val">${f1.toFixed(1)}%</span>
      `;
      f1Chart.appendChild(row);
    });
  }

  renderDirectory();
  renderF1Chart();
})();
