# core/constants.py

AIRPORTS = {
    "LTFM": {
        "name": "İstanbul Havalimanı (IST)",
        # OpenSky için Tarama Alanı (min_lat, min_lon, max_lat, max_lon)
        "bbox": (41.10, 28.50, 41.50, 29.00),
        # AI için Kule Konumu (lat, lon)
        "tower": (41.2769, 28.7297)
    },
    "LTFJ": {
        "name": "Sabiha Gökçen (SAW)",
        "bbox": (40.70, 29.10, 41.10, 29.50),
        "tower": (40.8983, 29.3092)
    },
    "LTAC": {
        "name": "Ankara Esenboğa (ESB)",
        "bbox": (39.90, 32.80, 40.30, 33.20),
        "tower": (40.1281, 32.9951)
    },
    "LTAI": {
        "name": "Antalya Havalimanı (AYT)",
        "bbox": (36.70, 30.60, 37.10, 31.00),
        "tower": (36.8987, 30.8005)
    },
    "LTBJ": {
        "name": "İzmir Adnan Menderes (ADB)",
        "bbox": (38.10, 27.00, 38.50, 27.30),
        "tower": (38.2924, 27.1570)
    }
}