import { Component } from "@angular/core";
import { RouterOutlet } from "@angular/router";

@Component({
  selector: "mex-root",
  imports: [RouterOutlet],
  templateUrl: "./app.html",
  styleUrl: "./app.scss",
})
/**
 * The EntryPoint-Component for the angular app.
 */
export class App {}
