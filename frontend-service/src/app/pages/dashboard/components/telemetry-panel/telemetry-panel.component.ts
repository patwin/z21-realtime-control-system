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
        borderColor: "#3b82f6",
        tension: 0.4,
        pointRadius: 0,
      }]
  }));


  chartOptions = {
    animation: false,
    plugins: {
      legend: {
        display: false
      },
      scales: {
        x: {display: false},
        y: {
          grid: {color: "rgba(255,255,255,0.05"},
          ticks: {
            color: '#a1a1aa',
            font: {size: 10}
          }
        }
      },
      elements: {
        point: {radius: 0},
        line: {borderWidth: 2}
      }
    }
  };
}
