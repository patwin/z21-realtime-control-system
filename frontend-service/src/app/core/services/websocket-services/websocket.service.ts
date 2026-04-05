import {Observable, Subject} from 'rxjs';


export abstract class WebsocketService<T> {
  /**
   * Abstrakte Basisklasse für WebSocket-Verbidnungen.
   * Kapselt WebSocket-Endpunkt, sorgt für automatische Wiederverbindungsversuche
   * nach Verbindungsabbrüchen und stellt eingehende Daten als reaktive RxJS-Streams zur Verfügung.
   */

  protected abstract readonly url: string;
  protected abstract readonly packageType: string;

  private readonly reconnectDelay = 5000

  private socket: WebSocket | null = null;
  private _dataSubject$ = new Subject<T>

  public readonly data$: Observable<T> = this._dataSubject$.asObservable();


  public getSocket(): WebSocket | null {
    return this.socket;
  }

  public getDataSubject$(): Subject<T> {
    return this._dataSubject$
  }

  protected connect(): void {
    console.log(`Verbinde WebSocket für ${this.url}...`);
    this.socket = new WebSocket(this.url);

    this.socket.onmessage = (event: MessageEvent) => {
      try {
        const data = JSON.parse(event.data);
        this._dataSubject$.next(data);
      } catch (e) {
        console.error(`Parsing Fehler von ${this.packageType}-Paket im ${this.url}-Socket`, e);
      }
    };

    this.socket.onclose = () => {
      console.log(`Verbindung zu ${this.url} getrennt. Versuche Reconnect in ${this.reconnectDelay} ms...`);
      setTimeout(() => this.connect(), this.reconnectDelay);
    };
  }
}
