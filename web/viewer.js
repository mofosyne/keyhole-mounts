// Shows the STL named in #view's data-src. Buttons with data-src switch it.
import * as THREE from "three"
import { OrbitControls } from "three/addons/controls/OrbitControls.js"
import { STLLoader } from "three/addons/loaders/STLLoader.js"

const box = document.querySelector("#view")

function start() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
  renderer.setPixelRatio(devicePixelRatio)
  box.replaceChildren(renderer.domElement)

  const scene = new THREE.Scene()
  const camera = new THREE.PerspectiveCamera(35, 1, 1, 5000)
  camera.up.set(0, 0, 1)
  const light = new THREE.DirectionalLight(0xffffff, 2.5)
  light.position.set(-1, -2, 3)
  camera.add(light)
  scene.add(camera, new THREE.HemisphereLight(0xffffff, 0x888899, 1.5))

  const mesh = new THREE.Mesh(undefined, new THREE.MeshStandardMaterial({ color: 0x3e999f, flatShading: true }))
  scene.add(mesh)

  const controls = new OrbitControls(camera, renderer.domElement)
  const draw = () => renderer.render(scene, camera)
  controls.addEventListener("change", draw)

  new ResizeObserver(() => {
    renderer.setSize(box.clientWidth, box.clientHeight)
    camera.aspect = box.clientWidth / box.clientHeight
    camera.updateProjectionMatrix()
    draw()
  }).observe(box)

  async function show(src) {
    const geometry = await new STLLoader().loadAsync(src)
    geometry.center()
    geometry.computeBoundingSphere()
    mesh.geometry = geometry
    camera.position.set(-0.5, -1.1, 1.3).setLength(geometry.boundingSphere.radius * 3.4 / Math.min(1, camera.aspect))
    controls.update()
    draw()
    box.dataset.shown = src
  }

  document.querySelectorAll("button[data-src]").forEach(b => b.onclick = () => show(b.dataset.src))
  return show(box.dataset.src)
}

try {
  await start()
} catch (error) {
  console.error(error)
  box.textContent = "No 3D preview in this browser. The downloads below still work."
}
