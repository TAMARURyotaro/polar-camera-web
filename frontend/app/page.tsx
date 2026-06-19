"use client";

import { useEffect, useState } from "react";

export default function Home() {
  const [time, setTime] = useState("loading...");
  const [mode, setMode] = useState("raw");
 const [imageUrl, setImageUrl] =
  useState("http://localhost:8000/raw");
  const [fps, setFps] = useState(0);
  
  const [running, setRunning] = useState(true);
  const [expanded, setExpanded] = useState<string | null>(null);

 const saveImage = async () => {
  const response = await fetch(imageUrl);
  const blob = await response.blob();

  const url = window.URL.createObjectURL(blob);

  const link = document.createElement("a");
  link.href = url;
  link.download = `polar_${Date.now()}.jpg`;

  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);

  window.URL.revokeObjectURL(url);
};

useEffect(() => {
  const updateTime = () => {

  fetch("http://localhost:8000/capture");

  fetch("http://localhost:8000/time")
      .then((res) => res.json())
      .then((data) => {
        setTime(data.time);
      });

    fetch("http://localhost:8000/status")
      .then((res) => res.json())
      .then((data) => {
        setFps(data.fps);

      const endpoint =
       mode === "raw"
        ? "raw"
        : mode === "dolp"
        ? "dolp"
        : "aolp";

      setImageUrl(
      `http://localhost:8000/${endpoint}?t=${Date.now()}`
      );
    });
  };

  if (running) {
    updateTime();
  }

  const interval = setInterval(() => {
    if (running) {
      updateTime();
    }
  }, 1000);

  return () => clearInterval(interval);
}, [running, mode]);

 return (
  <main className="min-h-screen p-4 max-w-7xl mx-auto">

    <h1 className="mb-6 text-4xl font-bold">
      Polar Camera Viewer
    </h1>

    <div className="flex gap-2 mb-6">
     
     <button
    onClick={() => {
    setMode("raw");
    setImageUrl(
      `http://localhost:8000/raw?t=${Date.now()}`
    );
  }}

  className={`px-4 py-2 rounded border ${
    mode === "raw"
      ? "bg-blue-500 text-white"
      : "bg-white text-black"
  }`}
>
  Raw
</button>

      <button
        onClick={() => {
          setMode("dolp");
          setImageUrl(
            `http://localhost:8000/dolp?t=${Date.now()}`
          );
          setExpanded(null);
        }}
        className={`px-4 py-2 rounded border ${
          mode === "dolp"
            ? "bg-blue-500 text-white"
            : "bg-white text-black"
        }`}
      >
        DoLP
      </button>

      <button
        onClick={() => {
          setMode("aolp");
          setImageUrl(
            `http://localhost:8000/aolp?t=${Date.now()}`
          );
          setExpanded(null);
        }}
        className={`px-4 py-2 rounded border ${
          mode === "aolp"
            ? "bg-blue-500 text-white"
            : "bg-white text-black"
        }`}
      >
        AoLP
      </button>
    </div>

    {expanded && (
      <div
        className="fixed inset-0 bg-black/70 flex items-center justify-center z-50"
        onClick={() => setExpanded(null)}
      >
        <div
          className="bg-white p-4 rounded-lg max-w-6xl w-[90%]"
          onClick={(e) => e.stopPropagation()}
        >
          <div className="flex justify-between items-center mb-2">
            <h2 className="text-2xl font-bold">
              {expanded}°
            </h2>

            <button
              onClick={() => setExpanded(null)}
              className="border px-3 py-1 rounded"
            >
              ✕
            </button>
          </div>

          <img
            src={imageUrl}
            alt={expanded}
            className="w-full rounded"
          />
        </div>
      </div>
    )}

    {mode === "raw" && (
      <div className="grid grid-cols-2 gap-2">

        <div>
          <h2 className="font-bold mb-1">0°</h2>
              <img
                src={`http://localhost:8000/raw0?t=${time}`}
                alt="0"
                onClick={() => setExpanded("0")}
                className="cursor-pointer w-full border rounded"
              />
        </div>

        <div>
          <h2 className="font-bold mb-1">45°</h2>
                <img
                   src={`http://localhost:8000/raw45?t=${time}`}
                  alt="45"
                  onClick={() => setExpanded("45")}
                  className="cursor-pointer w-full border rounded"
                />
        </div>

        <div>
          <h2 className="font-bold mb-1">90°</h2>
          <img
            src={`http://localhost:8000/raw90?t=${time}`}
            alt="90"
            onClick={() => setExpanded("90")}
            className="cursor-pointer w-full border rounded"
          />
        </div>

        <div>
          <h2 className="font-bold mb-1">135°</h2>
          <img
            src={`http://localhost:8000/raw135?t=${time}`}
            alt="135"
            onClick={() => setExpanded("135")}
            className="cursor-pointer w-full border rounded"
          />
        </div>

      </div>
    )}

    {mode === "dolp" && (
      <div className="flex justify-center">
        <img
          src={`http://localhost:8000/dolp?t=${time}`}
          alt="DoLP"
          className="w-full border rounded"
        />
      </div>
    )}

    {mode === "aolp" && (
      <div className="flex justify-center">
        <img
          src={`http://localhost:8000/aolp?t=${time}`}
          alt="AoLP"
          className="w-full border rounded"
        />
      </div>
    )}

    <div className="mt-4 flex justify-between items-center">

   <div>
  <p>Time : {time}</p>
  <p>FPS : {fps}</p>
</div>

      <div className="flex gap-2">

        <button
          onClick={() => setRunning(true)}
          className={`border px-4 py-2 rounded ${
            running
              ? "bg-green-500 text-white"
              : "bg-white text-black"
          }`}
        >
          ▶
        </button>

        <button
          onClick={() => setRunning(false)}
          className={`border px-4 py-2 rounded ${
            !running
              ? "bg-red-500 text-white"
              : "bg-white text-black"
          }`}
        >
          ⏸
        </button>

        <button
          onClick={saveImage}
          className="border px-4 py-2 rounded"
        >
          ⤓
        </button>

      </div>

    </div>

  </main>
);
}