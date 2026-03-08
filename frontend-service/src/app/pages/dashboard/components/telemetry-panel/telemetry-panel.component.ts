import {Component, computed, inject} from '@angular/core';
import { ChartModule } from 'primeng/chart';
import {TelemetryHistoryService} from '../../../../core/services/history-services/telemetry-history.service';
import {toSignal} from '@angular/core/rxjs-interop';

@Component({
  selector: 'app-telemetry-panel',
  imports: [
    ChartModule,
  ],
  templateUrl: './telemetry-panel.component.html',
  styleUrl: './telemetry-panel.component.css',
})
export class TelemetryPanelComponent {
  private historyService = inject(TelemetryHistoryService);

  historyState = toSignal(this.historyService.telemetryHistory$, {
    initialValue: []
  });

  speedData = computed(() => ({
    labels: this.historyState().map(() => ""),
    datasets: [
      {
        data: this.historyState().map(data => data.Speed),
        fill: true,
        borderColor: "#0c4a6e",
        backgroundColor: "rgba(12, 74, 110, 0.2)",
        tension: 0.4,
        pointRadius: 0,
      }]
  }));

  qosData = computed(() => ({
    labels: this.historyState().map(() => ""),
    datasets: [
      {
        data: this.historyState().map(data => data.QoS),
        fill: true,
        borderColor: "#0c4a6e",
        backgroundColor: "rgba(12, 74, 110, 0.2)",
        tension: 0.4,
        pointRadius: 0,
      }
    ]
  }));


  speedChartOptions = this.getChartOptions({ max: 260 });
  qosChartOptions = this.getChartOptions({suggestedMax: 50});

  private getChartOptions(config: { max?: number, suggestedMax?: number }) {
    return {
      animation: false,
      plugins: {
        legend: {
          display: false
        }
      },
      scales: {
        y: {
          min: 0,
          max: config.max,
          suggestedMax: config.suggestedMax,
          grid: {
            display: false //
          }
        },
        x: {
          display: true,
          grid: {
            display: false //
          },
          ticks: {
            display: true
          }
        }
      }
    }
  }
}
