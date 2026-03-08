import {Component, inject, signal, computed, DestroyRef} from '@angular/core';
import {Subject, throttleTime} from 'rxjs';
import {takeUntilDestroyed, toSignal} from '@angular/core/rxjs-interop';

import { SelectButtonModule } from 'primeng/selectbutton';
import { SliderModule } from 'primeng/slider';
import { FormsModule } from '@angular/forms';
import { DividerModule} from 'primeng/divider';

import { TelemetryWebsocketService } from '../../../../core/services/websocket-services/telemetry-websocket.service';
import { ControlWebsocketService } from '../../../../core/services/websocket-services/control-websocket.service';
import {LocoInfo, TelemetryData} from '../../../../data/models/loco.model';



@Component({
  selector: 'app-control-panel',
  imports: [
    SelectButtonModule,
    SliderModule,
    FormsModule,
    DividerModule
  ],
  templateUrl: './control-panel.component.html',
  styleUrl: './control-panel.component.css',
})
export class ControlPanelComponent {
  private wsTelemetry = inject(TelemetryWebsocketService);
  private wsControl = inject(ControlWebsocketService);
  private destroyRef = inject(DestroyRef);

  private step$ = new Subject<number>();

  // Flag zum verhindern des Springen des Sliders
  isDragging = false;


  telemetryState = toSignal(this.wsTelemetry.data$, {
    initialValue: {
      Type: "LAN_RAILCOM_DATACHANGED",
      LocoAddress: 3,
      ReceiveCounter: 0,
      ErrorCounter: 0,
      Options: 0,
      Speed: 0,
      QoS: 0
    } as TelemetryData
  });

  locoState = signal<LocoInfo>({
    Type: "LAN_X_LOCO_INFO",
    LocoAddress: 3,
    Direction: "forward",
    Step: 0,
    Light: false,
    Functions: {},
    Mode: 128,
    Busy: false,
  });

  directionOptions = [
    { label: "RÜCKWÄRTS", value: "backward" },
    { label: "HALT", value: "stop" },
    { label: "VORWÄRTS", value: "forward" }
  ]


  constructor() {
    this.wsControl.data$
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe((data) => {
        console.log("Control-Panel hat Daten empfangen: ", data);

        if (this.isDragging) {
          data.Step = this.locoState().Step;
        }
        this.locoState.set(data);
      });

    // Drosselung für Slider-Bewegung
    this.step$.pipe(
      throttleTime(100, undefined, { leading: true, trailing: true }),
      takeUntilDestroyed(this.destroyRef)
    ).subscribe(speed => {
      this.sendControlCommand(speed, this.locoState().Direction);
    })
  }

  // Berechnet die Anzeige für den Richtungs-Button
  currentDirection = computed(() => {
    const step = this.locoState().Step;
    const direction = this.locoState().Direction;

    if (step === 0)
      return "stop";

    return direction;
  });


  // SLIDER EVENTS //
  onSlide(newStep: number) {
    this.isDragging = true;
    this.locoState.update(data => ({...data, Step: newStep}));

    this.step$.next(newStep);
  }

  onSlideEnd(event: any) {
    this.sendControlCommand(event.value, this.locoState().Direction);

    this.isDragging = false;
  }

  // RICHTUNGSSTEUERUNG //
  onDirectionChange(event: any) {
    const value = event.value;
    if (!value) return;

    if (value === "stop") {
      this.stop();
    } else {
      this.setDirection(value);
    }
  }

  private stop() {
    this.locoState.update(step => ({
      ...step, Step: 0
    }));

    this.sendControlCommand(0, this.locoState().Direction);
  }

  private setDirection(direction: "forward" | "backward") {
    this.locoState.update(data => ({...data, Direction: direction}));
    this.sendControlCommand(this.locoState().Step, direction);
  }

  // KOMMUNIKATION //
  private sendControlCommand(step: number, direction: any) {
    this.wsControl.sendCommand({
      Type: "LAN_X_SET_LOCO_DRIVE",
      Payload: {
        LocoAddress: this.locoState()?.LocoAddress,
        Step: step,
        Direction: direction,
        EmergencyStop: false,
      }
    });
  }

}
