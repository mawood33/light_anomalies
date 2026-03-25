const API_BASE = (location.hostname === "localhost" || location.hostname === "127.0.0.1") ? "http://localhost:8000" : `${location.protocol}//${location.hostname}:8000`;

const map = L.map('map').setView([0,0], 2);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  maxZoom: 19,
  attribution: '&copy; OpenStreetMap contributors'
}).addTo(map);

const sensorsLayer = L.layerGroup().addTo(map);
const eventsLayer = L.geoJSON(null, {
  style: feature => {
    const s = feature.properties.score || 0;
    if (s >= 6) return {color: 'red', weight: 2};
    if (s >= 2) return {color: 'orange', weight: 1.5};
    return {color: 'green', weight: 1};
  },
  pointToLayer: (feature, latlng) => {
    const s = feature.properties.score || 0;
    const r = Math.min(20, 4 + (s*3));
    return L.circleMarker(latlng, {radius: r, fillOpacity: 0.7, color: (s>=2?'red':'green')});
  },
  onEachFeature: (feature, layer) => {
    const p = feature.properties || {};
    let html = `<div><strong>Event</strong><br/>Type: ${p.type||'n/a'}<br/>Score: ${p.score||0}<br/>Start: ${p.start_ts||''}<br/>End: ${p.end_ts||''}</div>`;
    layer.bindPopup(html);
  }
}).addTo(map);

const h3Layer = L.layerGroup().addTo(map);

const legend = L.control({position: 'bottomright'});
legend.onAdd = () => {
  const div = L.DomUtil.create('div','legend');
  div.innerHTML = `<b>Legend</b><br/><span style="color:red">●</span> High anomaly<br/><span style="color:orange">●</span> Medium<br/><span style="color:green">●</span> Normal`;
  return div;
};
legend.addTo(map);

async function loadEvents() {
  try {
    const url = `${API_BASE}/events/geojson`;
    const r = await fetch(url);
    const fc = await r.json();
    eventsLayer.clearLayers();
    eventsLayer.addData(fc);
    if (fc.features.length>0) {
      const bounds = eventsLayer.getBounds();
      if (bounds.isValid()) map.fitBounds(bounds.pad(1.2));
    }
  } catch (e) {
    console.error('loadEvents', e);
  }
}

async function loadH3(res=7) {
  try {
    const url = `${API_BASE}/events/geojson`;
    const r = await fetch(url);
    const fc = await r.json();
    h3Layer.clearLayers();
    fc.features.forEach(f => {
      const geom = f.geometry;
      if (geom && geom.type === "Point") {
        const [lon, lat] = geom.coordinates;
        L.circle([lat,lon], {radius: 20, color: 'blue', weight:1, fillOpacity:0.1}).addTo(h3Layer);
      }
    });
  } catch (e) {
    console.error('loadH3', e);
  }
}

function startSSE() {
  try {
    const sseURL = `${API_BASE}/stream/events`;
    const es = new EventSource(sseURL);
    es.onmessage = e => {
      try {
        const payload = JSON.parse(e.data);
        if (payload && payload.event && payload.event.geojson) {
          const f = payload.event.geojson;
          eventsLayer.addData(f);
        }
      } catch (err) { console.error('SSE parse', err); }
    };
    es.onerror = err => { console.error('SSE error', err); es.close(); setTimeout(startSSE, 2000); };
  } catch (e) {
    console.warn('SSE not available', e);
  }
}

loadEvents();
loadH3();
startSSE();

window.reloadEvents = loadEvents;
