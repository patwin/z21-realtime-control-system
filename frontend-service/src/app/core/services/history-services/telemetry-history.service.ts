import {inject, Injectable} from '@angular/core';
import {TelemetryWebsocketService} from '../websocket-services/telemetry-websocket.service';
import {TelemetryData} from '../../../data/models/loco.model';
import {Observable, scan} from 'rxjs';
import {shareReplay} from 'rxjs/operators';

@Injectable({
  providedIn: 'root',
})
export class TelemetryHistoryService {
  /**
   * Erstellt und verwaltet einen rollierenden Puffer der eingehenden Telemetriedaten.
   * Wird primär für Live-Graphen benötigt, die nicht nur den aktuellen Wert, sondern
   * zeitlichen Verlauf zeichnen müssen.   *
   */

  private ws = inject(TelemetryWebsocketService);

  public readonly telemetryHistory$: Observable<TelemetryData[]> = this.ws.data$.pipe(
      scan((buffer, next) => [...buffer, next].slice(-100), [] as TelemetryData[]),
      shareReplay(1)
  );
}
