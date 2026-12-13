// Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
// Contributor: Jean-Raynald de Dreuzy
// SPDX-License-Identifier: CECILL-2.1

(() => {
  "use strict";

  const FRAME_INTERVAL = 1000 / 30;

  const COLOR_STOPS = [
    [0.0, [253, 231, 37]],
    [0.25, [94, 201, 98]],
    [0.5, [33, 145, 140]],
    [0.75, [59, 82, 139]],
    [1.0, [68, 1, 84]],
  ];

  function colorAt(value, minimum, maximum, alpha = 1) {
    const span = Math.max(maximum - minimum, Number.EPSILON);
    const ratio = Math.min(1, Math.max(0, (value - minimum) / span));
    let left = COLOR_STOPS[0];
    let right = COLOR_STOPS[COLOR_STOPS.length - 1];
    for (let index = 1; index < COLOR_STOPS.length; index += 1) {
      if (ratio <= COLOR_STOPS[index][0]) {
        left = COLOR_STOPS[index - 1];
        right = COLOR_STOPS[index];
        break;
      }
    }
    const local = (ratio - left[0]) / Math.max(right[0] - left[0], Number.EPSILON);
    const rgb = left[1].map((channel, index) =>
      Math.round(channel + local * (right[1][index] - channel)),
    );
    return `rgba(${rgb[0]}, ${rgb[1]}, ${rgb[2]}, ${alpha})`;
  }

  function finiteExtent(values) {
    const finite = values.filter(Number.isFinite);
    if (!finite.length) return [-1, 1];
    let minimum = Math.min(...finite);
    let maximum = Math.max(...finite);
    if (minimum === maximum) {
      const padding = Math.max(Math.abs(minimum) * 0.05, 0.5);
      minimum -= padding;
      maximum += padding;
    }
    return [minimum, maximum];
  }

  class Usgs3dViewer {
    constructor(root, payload) {
      this.root = root;
      this.payload = payload;
      this.canvas = root.querySelector("canvas");
      this.context = this.canvas.getContext("2d", { alpha: false });
      this.selector = root.querySelector("[data-usgs-3d-scene]");
      this.toggle = root.querySelector('[data-usgs-3d-action="toggle"]');
      this.resetButton = root.querySelector('[data-usgs-3d-action="reset"]');
      this.axes = root.querySelector("[data-usgs-3d-axes]");
      this.note = root.querySelector("[data-usgs-3d-note]");
      this.colorMinimum = root.querySelector("[data-usgs-3d-color-min]");
      this.colorMaximum = root.querySelector("[data-usgs-3d-color-max]");
      this.sceneIndex = 0;
      this.yaw = -0.85;
      this.pitch = 0.48;
      this.zoom = 0.9;
      this.visible = true;
      this.frame = null;
      this.lastFrame = null;
      this.pointers = new Map();
      this.lastPinchDistance = null;
      this.reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      this.playing = !this.reducedMotion;
      this.deviceScale = 1;
      this.width = 1;
      this.height = 1;
      this.preparedScenes = payload.scenes.map((scene) => this.prepareScene(scene));
      this.populateControls();
      this.bindEvents();
      this.resizeObserver = new ResizeObserver(() => this.resize());
      this.resizeObserver.observe(this.canvas);
      this.intersectionObserver = new IntersectionObserver(
        ([entry]) => {
          this.visible = entry.isIntersecting;
          if (this.visible) this.requestRender();
        },
        { rootMargin: "120px" },
      );
      this.intersectionObserver.observe(root);
      this.updateScene();
      root.removeAttribute("aria-busy");
      root.classList.add("pyages-usgs-3d--ready");
    }

    prepareScene(scene) {
      const coordinates = [[], [], []];
      const prepared = { ...scene };
      if (scene.kind === "points") {
        prepared.renderPoints = scene.points.map((row) => {
          coordinates[0].push(row[0]);
          coordinates[1].push(row[1]);
          coordinates[2].push(row[2]);
          return {
            point: row.slice(0, 3),
            color: colorAt(
              row[3],
              this.payload.color.minimum,
              this.payload.color.maximum,
              0.66,
            ),
          };
        });
      } else {
        const vertices = [];
        for (let yIndex = 0; yIndex < scene.y.length; yIndex += 1) {
          for (let xIndex = 0; xIndex < scene.x.length; xIndex += 1) {
            const z = scene.z[yIndex][xIndex];
            const point = [scene.x[xIndex], scene.y[yIndex], z];
            vertices.push(point);
            coordinates[0].push(point[0]);
            coordinates[1].push(point[1]);
            if (Number.isFinite(z)) coordinates[2].push(z);
          }
        }
        const triangles = [];
        const width = scene.x.length;
        for (let yIndex = 0; yIndex < scene.y.length - 1; yIndex += 1) {
          for (let xIndex = 0; xIndex < scene.x.length - 1; xIndex += 1) {
            const topLeft = yIndex * width + xIndex;
            const topRight = topLeft + 1;
            const bottomLeft = topLeft + width;
            const bottomRight = bottomLeft + 1;
            for (const indices of [
              [topLeft, topRight, bottomRight],
              [topLeft, bottomRight, bottomLeft],
            ]) {
              const zValues = indices.map((index) => vertices[index][2]);
              if (!zValues.every(Number.isFinite)) continue;
              const colorValue = zValues.reduce((sum, value) => sum + value, 0) / 3;
              triangles.push({
                indices,
                color: colorAt(
                  colorValue,
                  this.payload.color.minimum,
                  this.payload.color.maximum,
                  0.94,
                ),
              });
            }
          }
        }
        prepared.renderVertices = vertices;
        prepared.renderTriangles = triangles;
      }
      for (const marker of scene.markers || []) {
        marker.point.forEach((value, index) => coordinates[index].push(value));
      }
      prepared.extents = coordinates.map(finiteExtent);
      return prepared;
    }

    populateControls() {
      this.payload.scenes.forEach((scene, index) => {
        const option = document.createElement("option");
        option.value = String(index);
        option.textContent = scene.label;
        this.selector.append(option);
      });
      this.updateToggleLabel();
      this.colorMinimum.textContent = this.payload.color.minimum.toFixed(2);
      this.colorMaximum.textContent = this.payload.color.maximum.toFixed(2);
    }

    bindEvents() {
      this.selector.addEventListener("change", () => {
        this.sceneIndex = Number(this.selector.value);
        this.resetView(false);
        this.updateScene();
      });
      this.toggle.addEventListener("click", () => {
        this.playing = !this.playing;
        this.updateToggleLabel();
        this.requestRender();
      });
      this.resetButton.addEventListener("click", () => this.resetView(true));
      this.canvas.addEventListener("pointerdown", (event) => this.pointerDown(event));
      this.canvas.addEventListener("pointermove", (event) => this.pointerMove(event));
      this.canvas.addEventListener("pointerup", (event) => this.pointerUp(event));
      this.canvas.addEventListener("pointercancel", (event) => this.pointerUp(event));
      this.canvas.addEventListener(
        "wheel",
        (event) => {
          event.preventDefault();
          this.pauseForInteraction();
          this.zoom = Math.min(1.8, Math.max(0.52, this.zoom * Math.exp(-event.deltaY * 0.001)));
          this.requestRender();
        },
        { passive: false },
      );
      this.canvas.addEventListener("keydown", (event) => this.keyDown(event));
    }

    pointerDown(event) {
      this.canvas.setPointerCapture(event.pointerId);
      this.pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
      this.pauseForInteraction();
      if (this.pointers.size === 2) this.lastPinchDistance = this.pinchDistance();
    }

    pointerMove(event) {
      const previous = this.pointers.get(event.pointerId);
      if (!previous) return;
      this.pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
      if (this.pointers.size === 1) {
        this.yaw += (event.clientX - previous.x) * 0.009;
        this.pitch = Math.min(
          1.25,
          Math.max(-1.15, this.pitch + (event.clientY - previous.y) * 0.007),
        );
      } else if (this.pointers.size === 2) {
        const distance = this.pinchDistance();
        if (this.lastPinchDistance) {
          this.zoom = Math.min(
            1.8,
            Math.max(0.52, this.zoom * (distance / this.lastPinchDistance)),
          );
        }
        this.lastPinchDistance = distance;
      }
      this.requestRender();
    }

    pointerUp(event) {
      this.pointers.delete(event.pointerId);
      if (this.pointers.size < 2) this.lastPinchDistance = null;
    }

    pinchDistance() {
      const [first, second] = [...this.pointers.values()];
      return Math.hypot(first.x - second.x, first.y - second.y);
    }

    keyDown(event) {
      const handled = ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "+", "-", " "];
      if (!handled.includes(event.key)) return;
      event.preventDefault();
      if (event.key === " ") {
        this.playing = !this.playing;
        this.updateToggleLabel();
      } else {
        this.pauseForInteraction();
        if (event.key === "ArrowLeft") this.yaw -= 0.08;
        if (event.key === "ArrowRight") this.yaw += 0.08;
        if (event.key === "ArrowUp") this.pitch = Math.max(-1.15, this.pitch - 0.06);
        if (event.key === "ArrowDown") this.pitch = Math.min(1.25, this.pitch + 0.06);
        if (event.key === "+") this.zoom = Math.min(1.8, this.zoom * 1.08);
        if (event.key === "-") this.zoom = Math.max(0.52, this.zoom / 1.08);
      }
      this.requestRender();
    }

    pauseForInteraction() {
      if (!this.playing) return;
      this.playing = false;
      this.updateToggleLabel();
    }

    resetView(render = true) {
      this.yaw = -0.85;
      this.pitch = 0.48;
      this.zoom = 0.9;
      if (render) this.requestRender();
    }

    updateToggleLabel() {
      this.toggle.textContent = this.playing ? "Pause rotation" : "Start rotation";
      this.toggle.setAttribute("aria-pressed", String(this.playing));
    }

    updateScene() {
      const scene = this.preparedScenes[this.sceneIndex];
      this.axes.textContent = `Axes: ${scene.axes.join(" / ")}`;
      this.note.textContent = scene.note;
      this.canvas.setAttribute("aria-label", `${this.payload.title}. ${scene.label}. ${scene.note}`);
      this.requestRender();
    }

    resize() {
      const rectangle = this.canvas.getBoundingClientRect();
      if (!rectangle.width || !rectangle.height) return;
      this.deviceScale = Math.min(window.devicePixelRatio || 1, 3);
      const width = Math.max(1, Math.round(rectangle.width * this.deviceScale));
      const height = Math.max(1, Math.round(rectangle.height * this.deviceScale));
      if (this.canvas.width !== width || this.canvas.height !== height) {
        this.canvas.width = width;
        this.canvas.height = height;
        this.width = width;
        this.height = height;
        this.requestRender();
      }
    }

    normalizedPoint(point, scene) {
      return point.map((value, index) => {
        const [minimum, maximum] = scene.extents[index];
        return ((value - minimum) / (maximum - minimum)) * 2 - 1;
      });
    }

    project(point, scene) {
      const [x, y, z] = this.normalizedPoint(point, scene);
      const cosineYaw = Math.cos(this.yaw);
      const sineYaw = Math.sin(this.yaw);
      const cosinePitch = Math.cos(this.pitch);
      const sinePitch = Math.sin(this.pitch);
      const xYaw = x * cosineYaw - y * sineYaw;
      const yYaw = x * sineYaw + y * cosineYaw;
      const depth = yYaw * cosinePitch - z * sinePitch;
      const vertical = yYaw * sinePitch + z * cosinePitch;
      const perspective = 3.8 / (3.8 - depth);
      const scale = Math.min(this.width, this.height) * 0.34 * this.zoom;
      return {
        x: this.width * 0.48 + xYaw * perspective * scale,
        y: this.height * 0.5 - vertical * perspective * scale,
        depth,
      };
    }

    drawFrame(scene) {
      const context = this.context;
      context.fillStyle = "#ffffff";
      context.fillRect(0, 0, this.width, this.height);
      const corners = [];
      for (const x of [scene.extents[0][0], scene.extents[0][1]]) {
        for (const y of [scene.extents[1][0], scene.extents[1][1]]) {
          for (const z of [scene.extents[2][0], scene.extents[2][1]]) {
            corners.push(this.project([x, y, z], scene));
          }
        }
      }
      const edges = [
        [0, 1], [0, 2], [0, 4], [1, 3], [1, 5], [2, 3],
        [2, 6], [3, 7], [4, 5], [4, 6], [5, 7], [6, 7],
      ];
      context.strokeStyle = "rgba(74, 85, 104, 0.28)";
      context.lineWidth = Math.max(1, this.deviceScale * 0.75);
      context.beginPath();
      for (const [start, end] of edges) {
        context.moveTo(corners[start].x, corners[start].y);
        context.lineTo(corners[end].x, corners[end].y);
      }
      context.stroke();
    }

    drawSurface(scene) {
      const projected = scene.renderVertices.map((point) =>
        Number.isFinite(point[2]) ? this.project(point, scene) : null,
      );
      const triangles = scene.renderTriangles
        .map((triangle) => ({
          ...triangle,
          projected: triangle.indices.map((index) => projected[index]),
        }))
        .sort(
          (left, right) =>
            left.projected.reduce((sum, point) => sum + point.depth, 0) -
            right.projected.reduce((sum, point) => sum + point.depth, 0),
        );
      const context = this.context;
      context.lineWidth = Math.max(0.5, this.deviceScale * 0.32);
      for (const triangle of triangles) {
        const [first, second, third] = triangle.projected;
        context.beginPath();
        context.moveTo(first.x, first.y);
        context.lineTo(second.x, second.y);
        context.lineTo(third.x, third.y);
        context.closePath();
        context.fillStyle = triangle.color;
        context.fill();
        context.strokeStyle = "rgba(15, 23, 42, 0.14)";
        context.stroke();
      }
    }

    drawPoints(scene) {
      const points = scene.renderPoints
        .map((item) => ({ ...item, projected: this.project(item.point, scene) }))
        .sort((left, right) => left.projected.depth - right.projected.depth);
      const radius = Math.max(1.15, this.deviceScale * 1.25);
      for (const item of points) {
        this.context.beginPath();
        this.context.arc(item.projected.x, item.projected.y, radius, 0, Math.PI * 2);
        this.context.fillStyle = item.color;
        this.context.fill();
      }
    }

    drawMarkers(scene) {
      const context = this.context;
      const radius = Math.max(5, this.deviceScale * 5.2);
      context.font = `${Math.max(11, this.deviceScale * 10)}px sans-serif`;
      context.textBaseline = "middle";
      for (const marker of scene.markers || []) {
        const point = this.project(marker.point, scene);
        context.beginPath();
        context.arc(point.x, point.y, radius, 0, Math.PI * 2);
        context.fillStyle = marker.color;
        context.fill();
        context.strokeStyle = "#111827";
        context.lineWidth = Math.max(1, this.deviceScale);
        context.stroke();
        context.fillStyle = "#111827";
        context.fillText(marker.label, point.x + radius + 4 * this.deviceScale, point.y);
      }
    }

    drawAxisLabels(scene) {
      const context = this.context;
      const origin = [
        scene.extents[0][0],
        scene.extents[1][0],
        scene.extents[2][0],
      ];
      const endpoints = [
        [scene.extents[0][1], origin[1], origin[2]],
        [origin[0], scene.extents[1][1], origin[2]],
        [origin[0], origin[1], scene.extents[2][1]],
      ];
      context.font = `600 ${Math.max(11, this.deviceScale * 10)}px sans-serif`;
      context.fillStyle = "#1f2937";
      endpoints.forEach((endpoint, index) => {
        const point = this.project(endpoint, scene);
        context.fillText(scene.axes[index], point.x + 5 * this.deviceScale, point.y);
      });
    }

    render() {
      if (!this.context || this.width <= 1 || this.height <= 1) return;
      const scene = this.preparedScenes[this.sceneIndex];
      this.drawFrame(scene);
      if (scene.kind === "surface") this.drawSurface(scene);
      else this.drawPoints(scene);
      this.drawMarkers(scene);
      this.drawAxisLabels(scene);
    }

    requestRender() {
      this.render();
      if (this.playing && this.visible && this.frame === null) {
        this.lastFrame = null;
        this.frame = window.requestAnimationFrame((timestamp) => this.animate(timestamp));
      }
    }

    animate(timestamp) {
      this.frame = null;
      if (!this.playing || !this.visible) return;
      if (this.lastFrame === null) {
        this.lastFrame = timestamp;
      } else {
        const elapsed = timestamp - this.lastFrame;
        if (elapsed >= FRAME_INTERVAL) {
          this.yaw += Math.min(80, elapsed) * 0.00014;
          this.lastFrame = timestamp;
          this.render();
        }
      }
      this.frame = window.requestAnimationFrame((next) => this.animate(next));
    }
  }

  function markError(root, error) {
    root.removeAttribute("aria-busy");
    root.classList.add("pyages-usgs-3d--error");
    const note = root.querySelector("[data-usgs-3d-note]");
    if (note) {
      note.textContent =
        "The interactive view could not be initialized; use the static plate below.";
    }
    console.error("Unable to initialize the PyAges USGS 3D viewer", error);
  }

  async function loadViewer(root) {
    if (root.dataset.loading === "true" || root.dataset.loaded === "true") return;
    root.dataset.loading = "true";
    try {
      const download = root.parentElement?.querySelector(
        'a[download][href$="objective_views_3d.json"]',
      );
      const payloadUrl = download?.href || root.dataset.payloadUrl;
      const response = await fetch(payloadUrl, {
        credentials: "same-origin",
      });
      if (!response.ok) {
        throw new Error(`Interactive data request failed (${response.status})`);
      }
      const payload = await response.json();
      if (
        payload.format_version !== 1 ||
        payload.case_key !== root.dataset.case ||
        !Array.isArray(payload.scenes) ||
        payload.scenes.length !== 4
      ) {
        throw new Error("Unsupported interactive data payload");
      }
      new Usgs3dViewer(root, payload);
      root.dataset.loaded = "true";
    } catch (error) {
      markError(root, error);
    } finally {
      delete root.dataset.loading;
    }
  }

  function initialize() {
    const roots = [...document.querySelectorAll(".pyages-usgs-3d")];
    if (!("IntersectionObserver" in window)) {
      roots.forEach((root) => loadViewer(root));
      return;
    }
    const loader = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          loader.unobserve(entry.target);
          loadViewer(entry.target);
        });
      },
      { rootMargin: "700px 0px" },
    );
    roots.forEach((root) => loader.observe(root));
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialize, { once: true });
  } else {
    initialize();
  }
})();
