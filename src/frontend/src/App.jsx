import { useEffect, useRef } from "react";
import { initializeApp } from "firebase/app";
import { getDatabase, ref, onValue } from "firebase/database";
import L from "leaflet";

// Import thư viện CSS
import "leaflet/dist/leaflet.css";
import "./App.css";

// 1. Khởi tạo cấu hình lấy từ file .env
// Lưu ý: với Vite, các biến môi trường cấu hình bắt đầu bằng VITE_
const firebaseConfig = {
  databaseURL: import.meta.env.VITE_FIREBASE_DATABASE_URL,
};

const app = initializeApp(firebaseConfig);
const db = getDatabase(app);

const App = () => {
  const mapRef = useRef(null);
  const busMarkersRef = useRef({});

  useEffect(() => {
    // 2. Khởi tạo bản đồ nếu chưa có
    if (!mapRef.current) {
      mapRef.current = L.map("map").setView([10.8231, 106.6297], 12);

      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors",
      }).addTo(mapRef.current);
    }

    // 3. Lắng nghe dữ liệu
    const liveBusesRef = ref(db, "live_buses");
    const unsubscribe = onValue(liveBusesRef, (snapshot) => {
      const data = snapshot.val();
      if (data) {
        Object.keys(data).forEach((vehicleId) => {
          const busInfo = data[vehicleId];
          const latLng = [busInfo.lat, busInfo.lng];

          // Nội dung HTML của cái bảng chú thích
          const popupContent = `<b>Biển số:</b> ${vehicleId}<br><b>Tốc độ:</b> ${busInfo.speed} km/h`;

          if (busMarkersRef.current[vehicleId]) {
            // NẾU XE ĐÃ CÓ TRÊN BẢN ĐỒ -> Di chuyển xe tới tọa độ mới
            busMarkersRef.current[vehicleId].setLatLng(latLng);
            busMarkersRef.current[vehicleId]
              .getPopup()
              .setContent(popupContent);
          } else {
            // NẾU LÀ XE MỚI XUẤT HIỆN -> Cắm marker mới trên bản đồ
            const marker = L.marker(latLng).addTo(mapRef.current);
            marker.bindPopup(popupContent);
            busMarkersRef.current[vehicleId] = marker;
          }
        });
      }
    });

    // Cleanup khi component unmount
    return () => {
      unsubscribe();
      if (mapRef.current) {
        mapRef.current.remove();
        mapRef.current = null;
      }
      busMarkersRef.current = {};
    };
  }, []);

  return (
    <div>
      <div id="header">🚍 Hệ Thống Giám Sát Xe Buýt TP.HCM (Vite + React)</div>
      <div id="map"></div>
    </div>
  );
};

export default App;
