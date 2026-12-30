// Cena da abertura: a aventureira anda até onde a pessoa clica, e a maga lança fogo.
const FRENTE = 0, ESQUERDA = 1, DIREITA = 2;
const PASSO_MS = 100;
const VELOCIDADE = 75; // pixels do desenho por segundo
const FOGO_MS = [110, 110, 140, ...Array(12).fill(70), ...Array(24).fill(50), ...Array(10).fill(60), ...Array(8).fill(90), 110];

const cena = document.getElementById('cena');
const heroina = document.getElementById('aventureira');
const maga = document.getElementById('maga');
const semMovimento = matchMedia('(prefers-reduced-motion: reduce)');

const tamanhoDoPixel = () => heroina.offsetWidth / 100;

function mostrarQuadro(elemento, coluna, linha) {
  elemento.style.backgroundPosition = `${-coluna * elemento.offsetWidth}px ${-linha * elemento.offsetHeight}px`;
}

// A posição é guardada como fração da largura, para continuar certa se a janela mudar de tamanho.
let posicao = 0.52, destino = posicao, andando = false;

function posicionar() {
  heroina.style.transform = `translateX(${Math.round(posicao * cena.clientWidth - heroina.offsetWidth / 2)}px)`;
}

function parar() {
  andando = false;
  mostrarQuadro(heroina, 0, FRENTE);
}

function andar() {
  andando = true;
  let anterior = performance.now();
  const inicio = anterior;
  requestAnimationFrame(function quadro(agora) {
    const passo = VELOCIDADE * tamanhoDoPixel() * Math.max(0, agora - anterior) / 1000 / cena.clientWidth;
    anterior = agora;
    const falta = destino - posicao;
    if (Math.abs(falta) <= passo) {
      posicao = destino;
      posicionar();
      return parar();
    }
    posicao += Math.sign(falta) * passo;
    posicionar();
    const coluna = Math.floor(Math.max(0, agora - inicio) / PASSO_MS) % 8;
    mostrarQuadro(heroina, coluna, falta < 0 ? ESQUERDA : DIREITA);
    requestAnimationFrame(quadro);
  });
}

function irPara(x) {
  const margem = heroina.offsetWidth * 0.3 / cena.clientWidth;
  destino = Math.min(1 - margem, Math.max(margem, x / cena.clientWidth));
  if (semMovimento.matches) {
    posicao = destino;
    posicionar();
  } else if (!andando) {
    andar();
  }
}

let lancando = false;

function lancarFogo() {
  if (lancando) return;
  lancando = true;
  let i = 0;
  (function proximo() {
    if (i === FOGO_MS.length) {
      lancando = false;
      return mostrarQuadro(maga, 0, 0);
    }
    mostrarQuadro(maga, i % 8, Math.floor(i / 8));
    setTimeout(proximo, FOGO_MS[i++]);
  })();
}

// A folha da maga é larga por causa do fogo; só o corpo dela conta como clique nela.
function clicouNaMaga(x) {
  const caixa = maga.getBoundingClientRect();
  const dentro = (x - caixa.left) / caixa.width;
  return dentro > 0.66 && dentro < 0.9;
}

cena.addEventListener('click', (evento) => {
  if (evento.target === maga) return; // teclado
  if (clicouNaMaga(evento.clientX)) lancarFogo();
  else irPara(evento.clientX - cena.getBoundingClientRect().left);
});
maga.addEventListener('click', lancarFogo);
addEventListener('resize', () => { posicionar(); if (!andando) parar(); });

posicionar();
if (!semMovimento.matches) setTimeout(lancarFogo, 900);
