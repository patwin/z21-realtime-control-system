import { inject, Injectable, signal } from '@angular/core';
import { TelemetryWebsocketService } from '../websocket-services/telemetry-websocket.service';
import {LocoInfo, TelemetryData} from '../../../data/models/loco.model';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { LogEntry } from '../../../data/models/logger.model';
import {ControlWebsocketService} from '../websocket-services/control-websocket.service';


@Injectable({
  providedIn: 'root',
})

export class LatencyLoggerService {
  /**
   * Service zur Messung und Aufzeichnung der End-to-End-Latenzeiten des Systems.
   * Bietet eine CSV-Exportfunktion zur Auswertung der Zeiten.
   */

  private wsTelemetry = inject(TelemetryWebsocketService);
  private wsControl = inject(ControlWebsocketService);

  public isRecording = signal(false);

  private telemetryLog: LogEntry[] = [];
  private controlLog: LogEntry[] = [];

  private readonly MAX_LOG_SIZE = 100000;


  constructor() {
    this.wsTelemetry.data$.pipe(takeUntilDestroyed()).subscribe(data => this.logData(this.telemetryLog, data, "LAN_RAILCOM_DATACHANGED"));
    this.wsControl.data$.pipe(takeUntilDestroyed()).subscribe(data => this.logData(this.controlLog, data, "LAN_X_LOCO_INFO"))
  }

  toggleRecording() {
    if (this.isRecording()) {
      this.isRecording.set(false);
    } else {
      this.telemetryLog = [];

      this.isRecording.set(true);
    }
  }

  downloadCsv(type: "LAN_RAILCOM_DATACHANGED" | "LAN_X_LOCO_INFO") {
    const data = type === "LAN_RAILCOM_DATACHANGED" ? this.telemetryLog : this.controlLog;

    if (data.length === 0) return alert("Keine Daten im Log.");

    const rows = data.map(row => `${row.type};${row.ts_recorded};${row.ts_frontend}`);
    const csv = ["Type;Timestamp_Recorded_NS;Frontend_Recorded_MS", ...rows].join("\n");

    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([csv], {type: "text/csv"}));
    link.download = `thesis_log_${type}_${Date.now()}.csv`;
    link.click();
  }

  private logData(buffer: LogEntry[], data: TelemetryData | LocoInfo, type: string) {
    if (!this.isRecording()) return;

    buffer.push({
      type: type,
      ts_recorded: data.Timestamp_Recorded,
      ts_frontend: Date.now(),
    });

    if (buffer.length > this.MAX_LOG_SIZE) buffer.shift();
  }
}
