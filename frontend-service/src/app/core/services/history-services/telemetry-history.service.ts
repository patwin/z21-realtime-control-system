import {inject, Injectable} from '@angular/core';
import {TelemetryWebsocketService} from '../websocket-services/telemetry-websocket.service';
import {TelemetryData} from '../../../data/models/loco.model';
import {Observable, scan} from 'rxjs';
import {shareReplay} from 'rxjs/operators';

@Injectable({
  providedIn: 'root',
})
export class TelemetryHistoryService {
  private ws = inject(TelemetryWebsocketService);

  public readonly telemetryHistory$: Observable<TelemetryData[]> = this.ws.data$.pipe(
      scan((buffer, next) => [...buffer, next].slice(-300), [] as TelemetryData[]),
      shareReplay(1)
  );
}
