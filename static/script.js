// SAFE 

// const svg = document.querySelector("svg");
// const inputs = document.getElementById("safe_open_input");
// const abrirBtn = document.getElementById("hover-area-abrir");
// const fecharBtn = document.getElementById("hover-area-fechar");
// let aberto = false;

// abrirBtn.addEventListener("click", () => {
//     if (!aberto) {
//         svg.classList.remove("fechando");
//         svg.classList.add("ativo");
//         aberto = true;

//         abrirBtn.style.pointerEvents = "none";
//         fecharBtn.style.pointerEvents = "auto";

//         inputs.insertAdjacentHTML("beforeend", `
//             <rect x="222" y="128" width="236" height="270" rx="12" fill="#570D15"/>
//             <foreignObject x="232" y="150" width="216" height="240">
//                 <div class="safe_div_foreignObject">
//                     <button class="safe_button" id="safe_button">Access Vault</button>
//                 </div>
//             </foreignObject>
//         `);
//     }
// });
// fecharBtn.addEventListener("click", () => {
//     if (aberto) {
//         svg.classList.remove("ativo");
//         svg.classList.add("fechando");
//         aberto = false;

//         fecharBtn.style.pointerEvents = "none"; 
//         abrirBtn.style.pointerEvents = "auto"; 

//         inputs.innerHTML = "";
//     }
// });


// const safe_button = document.getElementById("safe_button");
// let opened = false;
// safe_button.addEventListener("click", () => {
//     if (!opened) {
//         let overlay = document.createElement('div')
//         overlay.id = "safe_overlay"

//         Object.assign(overlay.style, {
//             position: 'fixed',
//             top: '0',
//             left: '0',
//             width: '60vw',
//             height: '60vh',
//             display: 'flex',
//             justifyContent: 'center',
//             alignItems: 'center'
//         });

//         const content = document.createElement('div');  
        
//         document.body.appendChild(overlay);
//     } 
// });










// const safe_div = document.getElementById("safe_outer_div");
// const original = safe_div.innerHTML; 

// function show_safe_input() {
//     safe_div.innerHTML = `
//         <button id="reset_interface_button">Go Back</button>

//     `;
// }

// function reset_safe_interface() {
//     safe_div.innerHTML = original;
// }

// document.addEventListener("click", (event) => {
//     if (event.target.id === "interface_button") show_safe_input();
//     if (event.target.id === "reset_interface_button") reset_safe_interface();
// });




// Reveal/hide de senha do vault
async function revealSecret(safeId, btn) {
    const display = document.getElementById("secret_" + safeId);
    if (display.dataset.revealed === "1") {
        display.textContent = "••••••••";
        display.dataset.revealed = "0";
        btn.textContent = "👁";
        return;
    }
    btn.disabled = true;
    const form = new FormData();
    form.append("safe_id", safeId);
    try {
        const res = await fetch("/safe/reveal", { method: "POST", body: form });
        const data = await res.json();
        if (data.secret) {
            display.textContent = data.secret;
            display.dataset.revealed = "1";
            btn.textContent = "🙈";
        } else {
            display.textContent = "[error]";
        }
    } catch (e) {
        display.textContent = "[error]";
    } finally {
        btn.disabled = false;
    }
}
