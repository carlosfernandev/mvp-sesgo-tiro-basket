import { useEffect, useMemo, useState } from "react";
import { createPortal } from "react-dom";
import { PHASE_COLORS, PHASE_LABELS } from "../types";
import type { Phase, PlottableRow } from "../types";

interface Props {
  sessionId: string;
  rows: PlottableRow[];
  currentFrame: number;
  fps: number | null;
  onSeek: (frame: number) => void;
}

export default function DatasetTable({
  sessionId,
  rows,
  currentFrame,
  fps,
  onSeek,
}: Props) {
  const [phaseFilter, setPhaseFilter] = useState<string>("all");
  const [searchTerm, setSearchTerm] = useState<string>("");
  const [isModalOpen, setIsModalOpen] = useState<boolean>(false);

  useEffect(() => {
    if (!isModalOpen) return;
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setIsModalOpen(false);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => {
      document.body.style.overflow = previousOverflow;
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, [isModalOpen]);

  // Metrics
  const totalFrames = rows.length;
  const validFrames = useMemo(
    () => rows.filter((r) => r["ángulo_codo"] != null).length,
    [rows]
  );
  const validPct =
    totalFrames > 0 ? Math.round((validFrames / totalFrames) * 100) : 0;

  // Filtered rows
  const filteredRows = useMemo(() => {
    return rows.filter((r) => {
      // Phase filter
      if (phaseFilter !== "all") {
        if (phaseFilter === "sin_deteccion") {
          if (r.fase_asignada !== "sin_deteccion" && r.fase_asignada !== "seguimiento") {
            return false;
          }
        } else if (r.fase_asignada !== phaseFilter) {
          return false;
        }
      }
      // Search by frame number
      if (searchTerm.trim() !== "") {
        const frameNum = String(r.frame);
        if (!frameNum.includes(searchTerm.trim())) {
          return false;
        }
      }
      return true;
    });
  }, [rows, phaseFilter, searchTerm]);

  // Export CSV helper
  const handleExportCsv = () => {
    const headers =
      "frame,timestamp_s,angulo_codo_deg,angulo_rodilla_deg,angulo_hombro_deg,fase_asignada\n";
    const body = rows
      .map((r) => {
        const codo = r["ángulo_codo"] != null ? r["ángulo_codo"].toFixed(1) : "";
        const rodilla =
          r["ángulo_rodilla"] != null ? r["ángulo_rodilla"].toFixed(1) : "";
        const hombro =
          r["ángulo_hombro"] != null ? r["ángulo_hombro"].toFixed(1) : "";
        return `${r.frame},${r.timestamp.toFixed(3)},${codo},${rodilla},${hombro},${r.fase_asignada}`;
      })
      .join("\n");

    const blob = new Blob([headers + body], {
      type: "text/csv;charset=utf-8;",
    });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `dataset_tiro_${sessionId}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const getPhaseColor = (fase: string) => {
    if (fase in PHASE_COLORS) {
      return PHASE_COLORS[fase as Phase];
    }
    return "#9ca3af";
  };

  const getPhaseLabel = (fase: string) => {
    if (fase === "seguimiento") {
      return "Post-tiro / Reposo";
    }
    if (fase in PHASE_LABELS) {
      return PHASE_LABELS[fase as Phase];
    }
    return fase;
  };

  const renderDatasetContent = (inModal: boolean) => {
    const searchId = inModal ? "frame-search-modal" : "frame-search";

    return (
      <>
        <div className="dataset-header">
          <div>
            <h3>Dataset de Ángulos Articulares</h3>
            <p className="dataset-subtitle">
              Telemetría cinemática de los fotogramas analizados. Haga clic en
              cualquier fila para posicionar el reproductor en ese instante.
            </p>
          </div>
          <div className="dataset-header-actions">
            <button
              type="button"
              className="export-btn"
              onClick={handleExportCsv}
              title="Descargar este conjunto de datos en formato CSV"
            >
              Descargar CSV
            </button>
            {inModal ? (
              <button
                type="button"
                className="icon-btn"
                onClick={() => setIsModalOpen(false)}
                aria-label="Cerrar pantalla completa"
                title="Cerrar (Esc)"
              >
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  aria-hidden="true"
                >
                  <line x1="18" y1="6" x2="6" y2="18" />
                  <line x1="6" y1="6" x2="18" y2="18" />
                </svg>
              </button>
            ) : (
              <button
                type="button"
                className="icon-btn"
                onClick={() => setIsModalOpen(true)}
                aria-label="Ver dataset en pantalla completa"
                title="Pantalla completa"
              >
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  aria-hidden="true"
                >
                  <polyline points="15 3 21 3 21 9" />
                  <polyline points="9 21 3 21 3 15" />
                  <line x1="21" y1="3" x2="14" y2="10" />
                  <line x1="3" y1="21" x2="10" y2="14" />
                </svg>
              </button>
            )}
          </div>
        </div>

        <div className="dataset-summary-bar">
          <div className="stat-item">
            <span className="stat-label">Total fotogramas:</span>
            <span className="stat-value">{totalFrames}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Con detección válida:</span>
            <span className="stat-value">
              {validFrames} ({validPct}%)
            </span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Cadencia:</span>
            <span className="stat-value">
              {fps != null && fps > 0 ? `${fps.toFixed(1)} FPS` : "30.0 FPS"}
            </span>
          </div>
        </div>

        <div className="dataset-controls">
          <div className="filter-group">
            <span className="control-label">Fase:</span>
            <div className="pill-filters">
              <button
                type="button"
                className={phaseFilter === "all" ? "pill active" : "pill"}
                onClick={() => setPhaseFilter("all")}
              >
                Todas ({totalFrames})
              </button>
              <button
                type="button"
                className={phaseFilter === "preparacion" ? "pill active" : "pill"}
                onClick={() => setPhaseFilter("preparacion")}
              >
                Preparación
              </button>
              <button
                type="button"
                className={phaseFilter === "elevacion" ? "pill active" : "pill"}
                onClick={() => setPhaseFilter("elevacion")}
              >
                Elevación
              </button>
              <button
                type="button"
                className={phaseFilter === "liberacion" ? "pill active" : "pill"}
                onClick={() => setPhaseFilter("liberacion")}
              >
                Liberación
              </button>
              <button
                type="button"
                className={
                  phaseFilter === "sin_deteccion" ? "pill active" : "pill"
                }
                onClick={() => setPhaseFilter("sin_deteccion")}
              >
                Fuera de tiro / Sin detección
              </button>
            </div>
          </div>

          <div className="search-group">
            <label htmlFor={searchId} className="control-label">
              Buscar fotograma:
            </label>
            <input
              id={searchId}
              type="text"
              className="search-input"
              placeholder="Ej. 42"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
        </div>

        <div
          className={
            inModal
              ? "dataset-table-wrapper dataset-table-wrapper-modal"
              : "dataset-table-wrapper"
          }
          tabIndex={0}
          role="region"
          aria-label="Tabla de datos de ángulos"
        >
          <table className="dataset-table">
            <thead>
              <tr>
                <th scope="col">Frame</th>
                <th scope="col">Tiempo (s)</th>
                <th scope="col">Ángulo Codo</th>
                <th scope="col">Ángulo Rodilla</th>
                <th scope="col">Ángulo Hombro</th>
                <th scope="col">Fase Identificada</th>
              </tr>
            </thead>
            <tbody>
              {filteredRows.length === 0 ? (
                <tr>
                  <td colSpan={6} className="empty-table-msg">
                    No se encontraron fotogramas con el filtro aplicado.
                  </td>
                </tr>
              ) : (
                filteredRows.map((row) => {
                  const isActive = row.frame === currentFrame;
                  const codo = row["ángulo_codo"];
                  const rodilla = row["ángulo_rodilla"];
                  const hombro = row["ángulo_hombro"];
                  const phaseColor = getPhaseColor(row.fase_asignada);

                  return (
                    <tr
                      key={row.frame}
                      className={isActive ? "dataset-row active" : "dataset-row"}
                      onClick={() => onSeek(row.frame)}
                      title={`Click para ir al frame ${row.frame}`}
                    >
                      <td className="cell-frame font-mono">{row.frame}</td>
                      <td className="cell-time font-mono">
                        {row.timestamp.toFixed(2)}s
                      </td>
                      <td className="cell-angle font-mono">
                        {codo != null ? `${codo.toFixed(1)}°` : "—"}
                      </td>
                      <td className="cell-angle font-mono">
                        {rodilla != null ? `${rodilla.toFixed(1)}°` : "—"}
                      </td>
                      <td className="cell-angle font-mono">
                        {hombro != null ? `${hombro.toFixed(1)}°` : "—"}
                      </td>
                      <td className="cell-phase">
                        <span
                          className="dataset-phase-badge"
                          style={{
                            backgroundColor: `${phaseColor}20`,
                            color: phaseColor,
                            borderColor: `${phaseColor}60`,
                          }}
                        >
                          <span
                            className="phase-dot"
                            style={{ backgroundColor: phaseColor }}
                          />
                          {getPhaseLabel(row.fase_asignada)}
                        </span>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </>
    );
  };

  return (
    <>
      <section className="dataset-container" aria-label="Dataset angular por frame">
        {renderDatasetContent(false)}
      </section>

      {isModalOpen &&
        createPortal(
          <div
            className="dataset-modal-backdrop"
            role="dialog"
            aria-modal="true"
            aria-label="Dataset de Ángulos Articulares en pantalla completa"
            onClick={() => setIsModalOpen(false)}
          >
            <div
              className="dataset-modal-content"
              onClick={(event) => event.stopPropagation()}
            >
              {renderDatasetContent(true)}
            </div>
          </div>,
          document.body
        )}
    </>
  );
}
