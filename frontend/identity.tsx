import React from "react";

export type IconName = "grid" | "search" | "people" | "lab" | "rules" | "guide" | "bag" | "cube" | "flag" | "file" | "calendar";

export function Icon({name}: {name: IconName}) {
  return <svg className="icon" aria-hidden="true" viewBox="0 0 24 24"><use href={"/static/icons.svg#" + name}/></svg>;
}

export function Brand() {
  return <div className="brand-block">
    <div className="brand"><img src="/static/sentinel.svg" alt="" width="43" height="44"/>Sentinel</div>
    <p>O caminho de cada comissão</p>
  </div>;
}
