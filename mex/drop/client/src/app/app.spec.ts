import type { ComponentFixture } from "@angular/core/testing";
import { TestBed } from "@angular/core/testing";

import { App } from "./app";

describe("App", () => {
  let fixture: ComponentFixture<App>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [App],
    }).compileComponents();

    fixture = TestBed.createComponent(App);
    await fixture.whenStable();
  });

  it("should create the app", () => {
    expect(fixture.componentInstance).toBeTruthy();
  });

  it("should render hello world", () => {
    const element = fixture.nativeElement as HTMLElement;
    expect(element.querySelector("[data-testid=hello-world]")?.textContent).toContain(
      "Hello World",
    );
  });
});
