
      // ===== Map & locate =====
      const HCMC_BBOX = {
        south: 10.3,
        west: 106.35,
        north: 11.2,
        east: 107.05,
      };
      const map = L.map("map").setView([10.78, 106.7], 12);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
      }).addTo(map);
      L.control.locate({ setView: true, flyTo: true }).addTo(map);

      // ===== Overlay helpers =====
      const overlay = document.getElementById("loadingOverlay");
      function showLoading(show) {
        overlay.style.display = show ? "flex" : "none";
        const v = document.getElementById("loadingVideo");
        if (show) {
          try {
            v.currentTime = 0;
            v.play();
          } catch {}
        } else {
          try {
            v.pause();
          } catch {}
        }
      }

      // ===== Markers & layers =====
      let startMarker = null,
        goalMarker = null;
      let polyA = null,
        polyH = null,
        polyB = null;
      let stopsPinsLayer = null,
        stopsLabelLayer = null;
      let lastStopsKept = [];
      let busLineLayer = null;
      // dashed walking layers
      let walkStartLine = null,
        walkGoalLine = null;

      const iconStart = L.divIcon({
        html: `<div style="background:#2563eb;width:20px;height:20px;border-radius:50%;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.4)"></div>`,
        iconSize: [20, 20],
        iconAnchor: [10, 10],
      });
      const iconGoal = L.divIcon({
        html: `<div style="background:#10b981;width:20px;height:20px;border-radius:50%;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.4)"></div>`,
        iconSize: [20, 20],
        iconAnchor: [10, 10],
      });

      function placeStart(lat, lng) {
        if (startMarker) startMarker.setLatLng([lat, lng]);
        else startMarker = L.marker([lat, lng], { icon: iconStart }).addTo(map);
      }
      function placeGoal(lat, lng) {
        if (goalMarker) goalMarker.setLatLng([lat, lng]);
        else goalMarker = L.marker([lat, lng], { icon: iconGoal }).addTo(map);
      }
      function ping(lat, lng, color) {
        const c = L.circleMarker([lat, lng], {
          radius: 18,
          color,
          weight: 2,
          fillOpacity: 0.2,
        }).addTo(map);
        setTimeout(() => map.removeLayer(c), 1000);
      }

      function clearPolylines() {
        [
          polyA,
          polyH,
          polyB,
          walkStartLine,
          walkGoalLine,
          busLineLayer,
        ].forEach((p) => {
          if (p) map.removeLayer(p);
        });
        polyA =
          polyH =
          polyB =
          walkStartLine =
          walkGoalLine =
          busLineLayer =
            null;
        clearStops();
      }
      function clearStops() {
        if (stopsPinsLayer) {
          map.removeLayer(stopsPinsLayer);
          stopsPinsLayer = null;
        }
        if (stopsLabelLayer) {
          map.removeLayer(stopsLabelLayer);
          stopsLabelLayer = null;
        }
        lastStopsKept = [];
      }
      function fitAll() {
        const layers = [];
        if (startMarker) layers.push(startMarker);
        if (goalMarker) layers.push(goalMarker);
        if (polyA) layers.push(polyA);
        if (polyH) layers.push(polyH);
        if (polyB) layers.push(polyB);
        if (walkStartLine) layers.push(walkStartLine);
        if (walkGoalLine) layers.push(walkGoalLine);
        if (layers.length)
          map.fitBounds(L.featureGroup(layers).getBounds().pad(0.2));
      }

      // ===== From/To autocomplete (Nominatim bounded) =====
      const fromInput = document.getElementById("fromInput");
      const toInput = document.getElementById("toInput");
      const fromList = document.getElementById("fromList");
      const toList = document.getElementById("toList");

      document.addEventListener("click", (e) => {
        if (!fromInput.parentElement.contains(e.target))
          fromList.innerHTML = "";
        if (!toInput.parentElement.contains(e.target)) toList.innerHTML = "";
      });

      let debFrom = null,
        debTo = null;
      fromInput.addEventListener("input", () => {
        clearTimeout(debFrom);
        const q = fromInput.value.trim();
        if (q.length < 2) {
          fromList.innerHTML = "";
          return;
        }
        debFrom = setTimeout(() => fetchSugg(q, "from"), 350);
      });
      toInput.addEventListener("input", () => {
        clearTimeout(debTo);
        const q = toInput.value.trim();
        if (q.length < 2) {
          toList.innerHTML = "";
          return;
        }
        debTo = setTimeout(() => fetchSugg(q, "to"), 350);
      });

      async function fetchSugg(q, which) {
        const viewbox = `${HCMC_BBOX.west},${HCMC_BBOX.north},${HCMC_BBOX.east},${HCMC_BBOX.south}`;
        const url = `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(
          q
        )}&format=json&limit=8&bounded=1&viewbox=${viewbox}`;
        let data = [];
        try {
          const res = await fetch(url, {
            headers: {
              Accept: "application/json",
              "Accept-Language": "vi",
              "User-Agent": "hcm-bus-route-demo/1.0",
            },
          });
          data = await res.json();
        } catch (_) {}
        const list = which === "from" ? fromList : toList;
        list.innerHTML = "";
        data.forEach((it) => {
          const li = document.createElement("li");
          li.innerHTML = `<b>${escapeHTML(it.display_name)}</b>`;
          li.onclick = () => {
            const lat = parseFloat(it.lat),
              lng = parseFloat(it.lon);
            if (which === "from") {
              fromInput.value = it.display_name;
              fromInput.dataset.lat = lat;
              fromInput.dataset.lng = lng;
              placeStart(lat, lng);
              ping(lat, lng, "#2563eb");
            } else {
              toInput.value = it.display_name;
              toInput.dataset.lat = lat;
              toInput.dataset.lng = lng;
              placeGoal(lat, lng);
              ping(lat, lng, "#10b981");
            }
            map.setView([lat, lng], 15);
            list.innerHTML = "";
          };
          list.appendChild(li);
        });
      }

      // ===== Buttons =====
      document.getElementById("btnUseMyLocation").onclick = () => {
        if (!navigator.geolocation) return alert("Geolocation not supported");
        navigator.geolocation.getCurrentPosition(
          (pos) => {
            const lat = pos.coords.latitude,
              lng = pos.coords.longitude;
            fromInput.value = "My location";
            fromInput.dataset.lat = lat;
            fromInput.dataset.lng = lng;
            placeStart(lat, lng);
            ping(lat, lng, "#2563eb");
            map.setView([lat, lng], 15);
          },
          (err) => alert("Geolocation error: " + err.message)
        );
      };
      document.getElementById("btnSwap").onclick = () => {
        const tV = fromInput.value,
          tLa = fromInput.dataset.lat,
          tLo = fromInput.dataset.lng;
        fromInput.value = toInput.value;
        fromInput.dataset.lat = toInput.dataset.lat;
        fromInput.dataset.lng = toInput.dataset.lng;
        toInput.value = tV;
        toInput.dataset.lat = tLa;
        toInput.dataset.lng = tLo;
        if (fromInput.dataset.lat && fromInput.dataset.lng)
          placeStart(+fromInput.dataset.lat, +fromInput.dataset.lng);
        if (toInput.dataset.lat && toInput.dataset.lng)
          placeGoal(+toInput.dataset.lat, +toInput.dataset.lng);
      };
      document.getElementById("btnPingStart").onclick = () => {
        if (startMarker) {
          const { lat, lng } = startMarker.getLatLng();
          ping(lat, lng, "#2563eb");
        }
      };
      document.getElementById("btnPingGoal").onclick = () => {
        if (goalMarker) {
          const { lat, lng } = goalMarker.getLatLng();
          ping(lat, lng, "#10b981");
        }
      };

      // ===== Run =====
      document.getElementById("btnRun").onclick = async () => {
        if (
          !fromInput.dataset.lat ||
          !fromInput.dataset.lng ||
          !toInput.dataset.lat ||
          !toInput.dataset.lng
        ) {
          return alert(
            "Bạn hãy chọn From và To từ gợi ý (hoặc dùng My location)."
          );
        }
        const algos = [];
        if (document.getElementById("chkA").checked) algos.push("a_star");
        if (document.getElementById("chkH").checked)
          algos.push("hill_climbing");
        if (document.getElementById("chkB").checked) algos.push("beam_hc");

        const payload = {
          start_lat: +fromInput.dataset.lat,
          start_lng: +fromInput.dataset.lng,
          goal_lat: +toInput.dataset.lat,
          goal_lng: +toInput.dataset.lng,
          radius: +(document.getElementById("radius")?.value || 3000),
          restarts: +(document.getElementById("restarts")?.value || 5),
          max_steps: +(document.getElementById("max_steps")?.value || 400),
          algos,
          weight: document.getElementById("weight").value,
          beam_width: +(document.getElementById("beam_width")?.value || 7),
          beam_max_steps: 800,
        };

        setStats("Running…");
        clearPolylines();
        showLoading(true);
        try {
          const res = await fetch("http://localhost:8000/live", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });
          if (!res.ok) throw new Error("HTTP " + res.status);
          const data = await res.json();
          await renderResults(data);
        } catch (e) {
          setStats("Error: " + e.message);
          console.error(e);
        } finally {
          showLoading(false);
        }
      };

      // ===== Render results =====
      async function renderResults(data) {
        const aCoords = data.polyline?.a_star || [];
        const hCoords = data.polyline?.hill_climbing || [];
        const bCoords = data.polyline?.beam_hc || [];

        if (aCoords.length)
          polyA = L.polyline(aCoords, { color: "#2563eb", weight: 5 }).addTo(
            map
          );
        if (hCoords.length >= 2)
          polyH = L.polyline(hCoords, {
            color: "#10b981",
            weight: 5,
            dashArray: "6,6",
          }).addTo(map);
        if (bCoords.length >= 2)
          polyB = L.polyline(bCoords, { color: "#800080", weight: 5 }).addTo(
            map
          );
        fitAll();

        const g = data.graph_stats || {};
        const a = data.a_star || {},
          h = data.hill_climbing || {},
          b = data.beam_hc || {};
        let html = `<div class="card" style="border-left-color:#64748b"><b>Graph</b><br/>Nodes: ${
          g.nodes ?? "—"
        }, Edges: ${g.edges ?? "—"}</div>`;
        if (Object.keys(a).length) html += card("A*", "#2563eb", a);
        if (Object.keys(h).length) html += card("Hill", "#10b981", h);
        if (Object.keys(b).length) html += card("Beam", "#800080", b);
        setStats(html);

        // base line ưu tiên A* → Beam → Hill
        const baseLine = aCoords.length
          ? aCoords
          : bCoords.length
          ? bCoords
          : hCoords;

        // Stops dọc tuyến + itinerary
        if (document.getElementById("toggleStops").checked && baseLine.length) {
          try {
            lastStopsKept = await renderStopsAlongPolyline(baseLine);
          } catch (e) {
            console.warn(e);
          }
        } else {
          clearStops();
        }

        // === NEW: cắt tuyến bus chỉ từ firstStop → lastStop ===
        if (lastStopsKept && lastStopsKept.length >= 2) {
          const firstStop = lastStopsKept[0];
          const lastStop = lastStopsKept[lastStopsKept.length - 1];

          // cắt polyline theo vị trí s (m) dọc tuyến
          const seg = clipPolylineBetweenStops(baseLine, firstStop, lastStop);
          if (seg.length >= 2) {
            // ẩn các line gốc hoặc để mờ (tùy thích):
            if (polyA) polyA.setStyle({ opacity: 0.2 });
            if (polyB) polyB.setStyle({ opacity: 0.2 });
            if (polyH) polyH.setStyle({ opacity: 0.2, dashArray: "6,6" });

            // vẽ bus segment nổi bật
            if (busLineLayer) map.removeLayer(busLineLayer);
            busLineLayer = L.polyline(seg, {
              color: "#2563eb",
              weight: 6,
              opacity: 0.95,
            }).addTo(map);
          }

          // dashed walking sẽ được vẽ ở buildPseudoItinerary (giữ nguyên)
          buildPseudoItinerary(seg.length ? seg : baseLine, lastStopsKept);
        } else {
          // nếu chưa có đủ trạm thì vẫn dựng từ toàn bộ line
          buildPseudoItinerary(baseLine, lastStopsKept);
        }
      }

      function card(name, color, obj) {
        return `<div class="card" style="border-left-color:${color}">
              <b style="color:${color}">${name}</b><br/>
              Distance: ${fmt(obj.distance_m)} m<br/>
              Time: ${fmt(obj.time_s)} s<br/>
              Expanded: ${fmt(obj.expanded)}<br/>
              Runtime: ${fmt(obj.runtime_ms)} ms<br/>
              Reason: ${obj.reason ?? "—"}
            </div>`;
      }
      function fmt(v) {
        return v === undefined || v === null || v === Infinity
          ? "—"
          : typeof v === "number"
          ? v.toFixed(1)
          : v;
      }
      function setStats(html) {
        document.getElementById("stats").innerHTML = html;
      }

      // Quick set by clicking map
      let clickMode = "from";
      map.on("click", (e) => {
        const { lat, lng } = e.latlng;
        if (clickMode === "from") {
          fromInput.value = `(${lat.toFixed(5)}, ${lng.toFixed(5)})`;
          fromInput.dataset.lat = lat;
          fromInput.dataset.lng = lng;
          placeStart(lat, lng);
          ping(lat, lng, "#2563eb");
          clickMode = "to";
        } else {
          toInput.value = `(${lat.toFixed(5)}, ${lng.toFixed(5)})`;
          toInput.dataset.lat = lat;
          toInput.dataset.lng = lng;
          placeGoal(lat, lng);
          ping(lat, lng, "#10b981");
          clickMode = "from";
        }
      });

      // ===== Stops-on-route via Overpass =====
      async function renderStopsAlongPolyline(coords) {
        clearStops();
        const pad = 0.01,
          bb = bboxOfCoords(coords);
        const south = (bb.s - pad).toFixed(6),
          west = (bb.w - pad).toFixed(6),
          north = (bb.n + pad).toFixed(6),
          east = (bb.e + pad).toFixed(6);

        const query = `[out:json][timeout:25];
          (node["highway"="bus_stop"](${south},${west},${north},${east});
           node["public_transport"="platform"](${south},${west},${north},${east}););
          out body;`;
        const data = await overpass(query);
        const nodes = (data.elements || []).filter((el) => el.type === "node");

        const maxDistM = +(document.getElementById("stopRadius").value || 60);
        const labelPx = +(document.getElementById("stopLabelPx").value || 14);

        // Lấy các trạm đủ gần tuyến
        const onRoute = [];
        for (const nd of nodes) {
          const proj = positionOnPolylineMeters([nd.lat, nd.lon], coords);
          if (proj.perpDistM <= maxDistM) {
            onRoute.push({
              lat: nd.lat,
              lng: nd.lon,
              name: nd.tags?.name || nd.tags?.["name:vi"] || "Trạm không tên",
              s: proj.s, // vị trí tích luỹ (m) kể từ đầu polyline
            });
          }
        }

        // Lọc trùng & SẮP XẾP theo thứ tự xuất hiện
        const kept = dedupByDistance(onRoute, 15).sort((a, b) => a.s - b.s);

        // Pins + labels (ẩn/hiện theo zoom)
        const pins = kept.map((s) =>
          L.marker([s.lat, s.lng], {
            icon: busPinIcon(),
            title: s.name,
          }).bindPopup(`<b>${escapeHTML(s.name)}</b>`)
        );
        stopsPinsLayer = L.layerGroup(pins).addTo(map);

        const labels = kept.map((s) =>
          L.marker([s.lat, s.lng], {
            icon: L.divIcon({
              className: "bus-stop-label",
              html: `<div style="font-size:${labelPx}px">${escapeHTML(
                s.name
              )}</div>`,
              iconSize: [0, 0],
              iconAnchor: [-8, -8],
            }),
          })
        );
        stopsLabelLayer = L.layerGroup(labels).addTo(map);

        updateStopLayerVisibility();
        map.off("zoomend", _onZoomToggleStops);
        map.on("zoomend", _onZoomToggleStops);

        return kept; // quan trọng: trả về theo thứ tự trên tuyến
      }

      function busPinIcon() {
        const svg = `<svg width="28" height="40" viewBox="0 0 28 40" xmlns="http://www.w3.org/2000/svg">
              <defs><filter id="sh" x="-20%" y="-20%" width="140%" height="140%">
                <feDropShadow dx="0" dy="1.5" stdDeviation="1.5" flood-color="#000" flood-opacity="0.3"/></filter></defs>
              <path d="M14 0 C6.5 0 1 5.5 1 13 c0 8.5 11 18.5 13 26 c2-7.5 13-17.5 13-26 C27 5.5 21.5 0 14 0z"
                fill="#16a34a" stroke="#fff" stroke-width="2" filter="url(#sh)"/>
              <rect x="7" y="8" width="14" height="11" rx="2" ry="2" fill="#ffffff"/>
              <rect x="9" y="10" width="10" height="6" rx="1" ry="1" fill="#16a34a"/>
              <circle cx="10.5" cy="21.5" r="1.5" fill="#ffffff"/>
              <circle cx="17.5" cy="21.5" r="1.5" fill="#ffffff"/>
            </svg>`;
        return L.divIcon({
          html: svg,
          iconSize: [28, 40],
          iconAnchor: [14, 38],
          popupAnchor: [0, -32],
        });
      }

      function _onZoomToggleStops() {
        updateStopLayerVisibility();
      }
      function updateStopLayerVisibility() {
        const minZ = +(document.getElementById("labelMinZoom").value || 16);
        const enough = map.getZoom() >= minZ;
        toggleLayer(stopsPinsLayer, enough);
        toggleLayer(stopsLabelLayer, enough);
      }
      function toggleLayer(layer, show) {
        if (!layer) return;
        const has = map.hasLayer(layer);
        if (show && !has) map.addLayer(layer);
        if (!show && has) map.removeLayer(layer);
      }

      // ===== Itinerary (no GTFS) + dashed walking polylines =====
      function buildPseudoItinerary(polyline, stops) {
        const cont = document.getElementById("itinerary");
        if (!polyline.length) {
          cont.innerHTML = `<div class="muted">Không có polyline để dựng hành trình.</div>`;
          return;
        }
        const s = startMarker?.getLatLng(),
          g = goalMarker?.getLatLng();
        if (!s || !g) {
          cont.innerHTML = `<div class="muted">Thiếu start/goal.</div>`;
          return;
        }

        // Nếu có trạm: dùng TRẠM ĐẦU & TRẠM CUỐI theo thứ tự trên tuyến
        const firstStop = stops && stops.length ? stops[0] : null;
        const lastStop = stops && stops.length ? stops[stops.length - 1] : null;

        // Xoá dashed cũ
        if (walkStartLine) {
          map.removeLayer(walkStartLine);
          walkStartLine = null;
        }
        if (walkGoalLine) {
          map.removeLayer(walkGoalLine);
          walkGoalLine = null;
        }

        // Vẽ dashed From→firstStop và lastStop→To (nếu có)
        if (firstStop) {
          walkStartLine = L.polyline(
            [
              [s.lat, s.lng],
              [firstStop.lat, firstStop.lng],
            ],
            { color: "#111827", weight: 4, dashArray: "4,8", opacity: 0.9 }
          ).addTo(map);
        }
        if (lastStop) {
          walkGoalLine = L.polyline(
            [
              [lastStop.lat, lastStop.lng],
              [g.lat, g.lng],
            ],
            { color: "#111827", weight: 4, dashArray: "4,8", opacity: 0.9 }
          ).addTo(map);
        }

        // Ước lượng thời gian
        const walkTime = (m) => Math.round(m / 1.4); // ~5 km/h
        const busDist = pathLengthMeters(polyline);
        const busTime = Math.round(busDist / 8.33); // ~30 km/h
        const dStart = firstStop
          ? haversine([s.lat, s.lng], [firstStop.lat, firstStop.lng])
          : 0;
        const dGoal = lastStop
          ? haversine([g.lat, g.lng], [lastStop.lat, lastStop.lng])
          : 0;

        let html = "";
        if (firstStop) {
          html += stepRow(
            "🚶",
            "Walk",
            `${dStart.toFixed(0)} m • ~${mins(walkTime(dStart))}`,
            `to stop`,
            chip(firstStop.name)
          );
        } else {
          html += stepRow("🚶", "Walk", "—", "(không có trạm đầu trên tuyến)");
        }

        html += stepRow(
          "🚌",
          "Bus segment",
          `${busDist.toFixed(0)} m • ~${mins(busTime)}`,
          chip("no GTFS")
        );

        if (lastStop) {
          html += stepRow(
            "🚶",
            "Walk",
            `${dGoal.toFixed(0)} m • ~${mins(walkTime(dGoal))}`,
            `from stop`,
            chip(lastStop.name)
          );
        } else {
          html += stepRow("🚶", "Walk", "—", "(không có trạm cuối trên tuyến)");
        }
        cont.innerHTML = html;
      }

      function stepRow(icon, title, main, extra1 = "", extra2 = "") {
        return `<div class="step">
              <div class="icon">${icon}</div>
              <div><div><b>${title}</b> &nbsp; ${extra1} ${extra2}</div>
              <div class="muted">${main}</div></div></div>`;
      }
      function chip(t) {
        return `<span class="chip">${escapeHTML(t)}</span>`;
      }
      function mins(sec) {
        const m = Math.round(sec / 60);
        return (m || 1) + " phút";
      }
      function findNearestStop(pt, stops, maxM) {
        if (!stops || !stops.length) return null;
        let best = null,
          bestD = Infinity;
        for (const s of stops) {
          const d = haversine(pt, [s.lat, s.lng]);
          if (d < bestD) {
            best = s;
            bestD = d;
          }
        }
        return bestD <= maxM ? best : null;
      }
      function pathLengthMeters(line) {
        let sum = 0;
        for (let i = 1; i < line.length; i++)
          sum += haversine(line[i - 1], line[i]);
        return sum;
      }

      // ===== Overpass helper =====
      async function overpass(query, retries = 2) {
        const eps = [
          "https://overpass-api.de/api/interpreter",
          "https://overpass.kumi.systems/api/interpreter",
          "https://overpass.nchc.org.tw/api/interpreter",
        ];
        let last = null;
        for (let i = 0; i < eps.length; i++) {
          try {
            const res = await fetch(eps[i], {
              method: "POST",
              headers: {
                "Content-Type":
                  "application/x-www-form-urlencoded; charset=UTF-8",
              },
              body: "data=" + encodeURIComponent(query),
            });
            if (!res.ok) throw new Error("HTTP " + res.status);
            return await res.json();
          } catch (e) {
            last = e;
          }
          if (i < retries)
            await new Promise((r) => setTimeout(r, 400 * (i + 1)));
        }
        throw last || new Error("Overpass failed");
      }

      // ===== Geometry helpers =====
      function bboxOfCoords(coords) {
        let s = 90,
          n = -90,
          w = 180,
          e = -180;
        coords.forEach(([lat, lng]) => {
          if (lat < s) s = lat;
          if (lat > n) n = lat;
          if (lng < w) w = lng;
          if (lng > e) e = lng;
        });
        return { s, w, n, e };
      }
      function distancePointToPolylineMeters(p, line) {
        let best = Infinity;
        for (let i = 1; i < line.length; i++) {
          const d = distancePointToSegmentMeters(p, line[i - 1], line[i]);
          if (d < best) best = d;
        }
        return best;
      }
      function distancePointToSegmentMeters(p, a, b) {
        const toRad = (x) => (x * Math.PI) / 180,
          R = 6371000;
        const lat = toRad(p[0]);
        const x = (lon) => toRad(lon) * Math.cos(lat);
        const A = { x: x(a[1]), y: toRad(a[0]) },
          B = { x: x(b[1]), y: toRad(b[0]) },
          P = { x: x(p[1]), y: toRad(p[0]) };
        const ABx = B.x - A.x,
          ABy = B.y - A.y,
          APx = P.x - A.x,
          APy = P.y - A.y;
        const ab2 = ABx * ABx + ABy * ABy;
        let t = ab2 ? (APx * ABx + APy * ABy) / ab2 : 0;
        t = Math.max(0, Math.min(1, t));
        const Hx = A.x + t * ABx,
          Hy = A.y + t * ABy;
        const dx = P.x - Hx,
          dy = P.y - Hy;
        const distRad = Math.sqrt(dx * dx + dy * dy);
        return R * distRad;
      }
      function dedupByDistance(points, minMeters) {
        const out = [];
        for (const p of points) {
          let ok = true;
          for (const q of out) {
            if (haversine([p.lat, p.lng], [q.lat, q.lng]) < minMeters) {
              ok = false;
              break;
            }
          }
          if (ok) out.push(p);
        }
        return out;
      }
      function haversine(a, b) {
        const toRad = (x) => (x * Math.PI) / 180,
          R = 6371000;
        const dLat = toRad(b[0] - a[0]),
          dLon = toRad(b[1] - a[1]);
        const s1 = Math.sin(dLat / 2),
          s2 = Math.sin(dLon / 2);
        const h =
          s1 * s1 + Math.cos(toRad(a[0])) * Math.cos(toRad(b[0])) * s2 * s2;
        return 2 * R * Math.asin(Math.min(1, Math.sqrt(h)));
      }
      function escapeHTML(s) {
        return String(s).replace(
          /[&<>"'`=\/]/g,
          (c) =>
            ({
              "&": "&amp;",
              "<": "&lt;",
              ">": "&gt;",
              '"': "&quot;",
              "'": "&#39;",
              "/": "&#x2F;",
              "`": "&#x60;",
              "=": "&#x3D;",
            }[c])
        );
      }
      // Trả về { s: quãng đường tính từ đầu tuyến tới hình chiếu (m), perpDistM: khoảng cách vuông góc tới tuyến (m) }
      function positionOnPolylineMeters(p, line) {
        let sAccum = 0; // độ dài tích luỹ
        let best = { s: 0, perpDistM: Infinity };
        for (let i = 1; i < line.length; i++) {
          const a = line[i - 1],
            b = line[i];
          const segLen = haversine(a, b);
          // hình chiếu P lên đoạn AB trong không gian phẳng x≈lon*cosφ, y≈lat
          const proj = projectPointToSegment(p, a, b); // trả về {t in [0,1], distM}
          const sHere = sAccum + proj.t * segLen;
          if (proj.distM < best.perpDistM) {
            best = { s: sHere, perpDistM: proj.distM };
          }
          sAccum += segLen;
        }
        return best;
      }
      // Tính vị trí theo mét trên tuyến + khoảng cách vuông góc
      function positionOnPolylineMeters(p, line) {
        let sAccum = 0,
          best = { s: 0, perpDistM: Infinity };
        for (let i = 1; i < line.length; i++) {
          const a = line[i - 1],
            b = line[i];
          const segLen = haversine(a, b);
          const proj = projectPointToSegment(p, a, b); // {t in [0,1], distM}
          const sHere = sAccum + proj.t * segLen;
          if (proj.distM < best.perpDistM)
            best = { s: sHere, perpDistM: proj.distM, i0: i - 1, t: proj.t };
          sAccum += segLen;
        }
        return best; // có thể dùng thêm i0,t nếu cần
      }

      function projectPointToSegment(p, a, b) {
        const toRad = (x) => (x * Math.PI) / 180,
          R = 6371000;
        const lat = toRad(p[0]);
        const x = (lon) => toRad(lon) * Math.cos(lat);
        const A = { x: x(a[1]), y: toRad(a[0]) },
          B = { x: x(b[1]), y: toRad(b[0]) },
          P = { x: x(p[1]), y: toRad(p[0]) };
        const ABx = B.x - A.x,
          ABy = B.y - A.y,
          APx = P.x - A.x,
          APy = P.y - A.y;
        const ab2 = ABx * ABx + ABy * ABy;
        let t = ab2 ? (APx * ABx + APy * ABy) / ab2 : 0;
        t = Math.max(0, Math.min(1, t));
        const Hx = A.x + t * ABx,
          Hy = A.y + t * ABy;
        const dx = P.x - Hx,
          dy = P.y - Hy;
        return { t, distM: R * Math.sqrt(dx * dx + dy * dy) };
      }

      // Tạo mảng độ dài tích luỹ (m) cho các đỉnh polyline
      function cumulativeS(line) {
        const S = [0];
        for (let i = 1; i < line.length; i++)
          S[i] = S[i - 1] + haversine(line[i - 1], line[i]);
        return S;
      }

      // Nội suy điểm tại vị trí s giữa hai đỉnh
      function interpolatePoint(a, b, t) {
        // t in [0,1]
        return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
      }

      // Cắt theo khoảng sStart..sEnd (m) trên polyline, có nội suy ở 2 đầu
      function clipPolylineByS(line, sStart, sEnd) {
        if (sEnd <= sStart) return [];
        const S = cumulativeS(line);
        const n = line.length;
        const out = [];

        // tìm đoạn chứa sStart
        let iStart = 1;
        while (iStart < n && S[iStart] < sStart) iStart++;
        let iEnd = 1;
        while (iEnd < n && S[iEnd] < sEnd) iEnd++;

        // điểm đầu
        if (iStart >= n) return [];
        const segLenStart = S[iStart] - S[iStart - 1] || 1e-9;
        const t0 = Math.max(
          0,
          Math.min(1, (sStart - S[iStart - 1]) / segLenStart)
        );
        out.push(interpolatePoint(line[iStart - 1], line[iStart], t0));

        for (let k = iStart; k < Math.min(iEnd, n - 1); k++) out.push(line[k]);

        // điểm cuối
        if (iEnd < n) {
          const segLenEnd = S[iEnd] - S[iEnd - 1] || 1e-9;
          const t1 = Math.max(0, Math.min(1, (sEnd - S[iEnd - 1]) / segLenEnd));
          out.push(interpolatePoint(line[iEnd - 1], line[iEnd], t1));
        } else {
          out.push(line[n - 1]);
        }

        return out;
      }

      // Cắt polyline theo 2 TRẠM (dùng chiếu vuông góc → sStart/sEnd)
      function clipPolylineBetweenStops(line, stopA, stopB) {
        const posA = positionOnPolylineMeters([stopA.lat, stopA.lng], line);
        const posB = positionOnPolylineMeters([stopB.lat, stopB.lng], line);
        const s0 = Math.min(posA.s, posB.s),
          s1 = Math.max(posA.s, posB.s);
        return clipPolylineByS(line, s0, s1);
      }
    