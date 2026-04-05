import { Component, computed, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';

import { ChartModule } from 'primeng/chart';
import { ButtonModule } from 'primeng/button';

import { TelemetryHistoryService } from '../../../../core/services/history-services/telemetry-history.service';
import { ControlWebsocketService } from '../../../../core/services/websocket-services/control-websocket.service';

import {LocoInfo} from '../../../../data/models/loco.model';
import {LatencyLoggerService} from '../../../../core/services/evaluation-services/latency-logger.service';


@Component({
  selector: 'app-telemetry-panel',
  imports: [
    ChartModule,
    ButtonModule,
  ],
  templateUrl: './telemetry-panel.component.html',
  styleUrl: './telemetry-panel.component.css',
})


export class TelemetryPanelComponent {
  private historyService = inject(TelemetryHistoryService);
  private wsControl = inject(ControlWebsocketService);

  private logger = inject(LatencyLoggerService);

  historyState = toSignal(this.historyService.telemetryHistory$, {
    initialValue: []
  });

  locoState = toSignal(this.wsControl.data$, {
    initialValue: {
      Type: "LAN_X_LOCO_INFO",
      LocoAddress: 3,
      Direction: "forward",
      Step: 0,
      Light: false,
      Functions: {},
      Mode: 128,
      Busy: false,
    } as LocoInfo
  });

  lastSpeed = computed(() => this.historyState().at(-1)?.Speed ?? 0);
  lastQos = computed(() => this.historyState().at(-1)?.QoS ?? 0);

  // Berechnet das Datenset für Geschwindigkeitsdiagramm
  speedData = computed(() => ({
    labels: this.historyState().map(() => ""),
    datasets: [this.createDataset(this.historyState().map(data => data.Speed))]
  }));

  // Berechnet das Datenset für Quality-of-Serivce-Diagramm
  qosData = computed(() => ({
    labels: this.historyState().map(() => ""),
    datasets: [this.createDataset(this.historyState().map(data => data.QoS))]
  }));

  isRecording = this.logger.isRecording;

  speedChartOptions = this.getChartOptions({ max: 260 });
  qosChartOptions = this.getChartOptions({suggestedMax: 50});

  private getChartOptions(config: { max?: number, suggestedMax?: number }) {
    return {
      animation: false,
      plugins: {
        legend: { display: false }
      },
      scales: {
        y: {
          min: 0,
          max: config.max,
          suggestedMax: config.suggestedMax,
          grid: { display: false }
        },
        x: {
          display: true,
          grid: { display: false },
          ticks: { display: false }
        }
      }
    }
  }

  private createDataset(dataArray: number[]) {
    return {
      data: dataArray,
      fill: true,
      borderColor: "#0c4a6e",
      backgroundColor: "rgba(12, 74, 110, 0.2)",
      tension: 0.4,
      pointRadius: 0,
    }
  }

  sendEStop() {
    this.wsControl.sendCommand({
      Type: "LAN_X_SET_LOCO_DRIVE",
      Payload: {
        LocoAddress: this.locoState().LocoAddress,
        Direction: this.locoState().Direction,
        Step: 0,
        EmergencyStop: true,
      }
    })
  }

  toggleRecording() {
    this.logger.toggleRecording();
  }

  downloadCSV(type: "LAN_RAILCOM_DATACHANGED" | "LAN_X_LOCO_INFO") {
    this.logger.downloadCsv(type);
  }
}
