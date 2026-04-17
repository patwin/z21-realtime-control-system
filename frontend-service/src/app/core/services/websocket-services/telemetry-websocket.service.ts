import { Injectable } from '@angular/core';
import { merge, of, timer } from 'rxjs';
import { switchMap, startWith, shareReplay, map } from 'rxjs/operators';

import {WebsocketService} from './websocket.service';
import {TelemetryData} from '../../../data/models/loco.model';

@Injectable({
  providedIn: 'root',
})
export class TelemetryWebsocketService extends WebsocketService<TelemetryData> {
  /**
   * Konkrete Implementierung des WebSocketService für die Telemetriedaten.
   * Baut die Verbindung zum Backend auf und empfängt die kontinuierlichen Telemetriedaten und leitet
   * daraus zusätzlich den Online-Status der Lok ab.
   */

  protected readonly url = "ws://127.0.0.1:8000/ws/telemetry"
  protected packageType = "LAN_RAILCOM_DATACHANGED";

  constructor() {
    super();
    this.connect();
  }

  // Berechnet Online-Status der Lokomotive. Wenn 2 Sekunden lang keine neue Daten eingehen, wird der Status
  // auf Offline gesetzt.
  public isOnline$ = this.getDataSubject$().pipe(
    switchMap(() => merge(of(true), timer(2000).pipe(map(() => false)))),
    startWith(false),
    shareReplay(1),
  )
}
