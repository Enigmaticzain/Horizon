import { useEffect, useRef, useState } from 'react'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js'
import { OBJLoader } from 'three/examples/jsm/loaders/OBJLoader.js'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'

interface Props { url: string; extension: string; filename: string }

export default function Viewer({ url, extension, filename }: Props) {
  const mount = useRef<HTMLDivElement>(null)
  const resetView = useRef<() => void>(() => undefined)
  const [error, setError] = useState('')

  useEffect(() => {
    const container = mount.current
    if (!container || !url) return
    setError('')
    let renderer: THREE.WebGLRenderer
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true })
    } catch {
      setError('WebGL is unavailable in this browser. You can still download the native file.')
      return
    }
    let disposed = false
    let animation = 0
    const width = Math.max(container.clientWidth, 320)
    const height = Math.max(container.clientHeight, 360)
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    renderer.setSize(width, height)
    renderer.outputColorSpace = THREE.SRGBColorSpace
    renderer.domElement.setAttribute('aria-label', `3D preview of ${filename}`)
    container.appendChild(renderer.domElement)

    const scene = new THREE.Scene()
    scene.background = new THREE.Color('#111b23')
    const camera = new THREE.PerspectiveCamera(42, width / height, 0.01, 10000)
    camera.position.set(4, 3, 5)
    const controls = new OrbitControls(camera, renderer.domElement)
    controls.enableDamping = true
    controls.dampingFactor = 0.08
    controls.target.set(0, 0, 0)
    scene.add(new THREE.HemisphereLight('#d9e8ef', '#26343d', 2.2))
    const key = new THREE.DirectionalLight('#ffffff', 3)
    key.position.set(4, 8, 5)
    scene.add(key)
    const fill = new THREE.DirectionalLight('#8bb7c9', 1.4)
    fill.position.set(-5, 2, -4)
    scene.add(fill)
    const grid = new THREE.GridHelper(20, 20, '#40515b', '#26353e')
    grid.position.y = -1.5
    scene.add(grid)
    const axes = new THREE.AxesHelper(1.2)
    axes.position.set(-1.2, -1.45, 1.2)
    scene.add(axes)

    const home = new THREE.Vector3(4, 3, 5)
    const fit = (object: THREE.Object3D) => {
      if (disposed) return
      const box = new THREE.Box3().setFromObject(object)
      if (box.isEmpty()) return
      const center = box.getCenter(new THREE.Vector3())
      const size = box.getSize(new THREE.Vector3())
      const maxDimension = Math.max(size.x, size.y, size.z, 0.001)
      object.position.sub(center)
      const distance = maxDimension * 1.65
      home.set(distance * 0.85, distance * 0.65, distance)
      camera.position.copy(home)
      camera.near = Math.max(maxDimension / 1000, 0.0001)
      camera.far = Math.max(maxDimension * 100, 100)
      camera.updateProjectionMatrix()
      controls.target.set(0, 0, 0)
      controls.update()
      grid.position.y = -size.y / 2 - maxDimension * 0.08
      grid.scale.setScalar(Math.max(maxDimension / 10, 0.1))
      axes.position.set(-maxDimension * 0.65, grid.position.y + 0.03, maxDimension * 0.65)
      axes.scale.setScalar(Math.max(maxDimension / 10, 0.1))
    }
    resetView.current = () => {
      camera.position.copy(home)
      controls.target.set(0, 0, 0)
      controls.update()
    }

    const prepare = (object: THREE.Object3D) => {
      object.traverse((child) => {
        if (child instanceof THREE.Mesh) {
          child.castShadow = true
          child.receiveShadow = true
          if (!child.material) child.material = new THREE.MeshStandardMaterial({ color: '#a9b9c2', metalness: 0.35, roughness: 0.48 })
        }
      })
      scene.add(object)
      fit(object)
    }
    const fail = () => { if (!disposed) setError(`Could not render ${filename}. The native file is still available for download.`) }
    if (extension === '.stl') {
      new STLLoader().load(url, (geometry) => {
        geometry.computeVertexNormals()
        prepare(new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({ color: '#b5c4cb', metalness: 0.42, roughness: 0.42 })))
      }, undefined, fail)
    } else if (extension === '.obj') {
      new OBJLoader().load(url, prepare, undefined, fail)
    } else if (extension === '.glb' || extension === '.gltf') {
      new GLTFLoader().load(url, (gltf) => prepare(gltf.scene), undefined, fail)
    } else {
      fail()
    }

    const resize = () => {
      if (disposed || !container) return
      const w = Math.max(container.clientWidth, 320)
      const h = Math.max(container.clientHeight, 360)
      camera.aspect = w / h
      camera.updateProjectionMatrix()
      renderer.setSize(w, h)
    }
    const observer = new ResizeObserver(resize)
    observer.observe(container)
    const animate = () => {
      if (disposed) return
      controls.update()
      renderer.render(scene, camera)
      animation = requestAnimationFrame(animate)
    }
    animate()
    return () => {
      disposed = true
      cancelAnimationFrame(animation)
      observer.disconnect()
      controls.dispose()
      scene.traverse((object) => {
        if (object instanceof THREE.Mesh) {
          object.geometry?.dispose()
          const materials = Array.isArray(object.material) ? object.material : [object.material]
          materials.forEach((material) => material?.dispose())
        }
      })
      renderer.dispose()
      if (renderer.domElement.parentNode === container) container.removeChild(renderer.domElement)
    }
  }, [url, extension, filename])

  return <div className="viewer-wrap">
    <div className="viewer-toolbar"><span>PERSPECTIVE / ORBIT</span><button className="text-button" onClick={() => resetView.current()}>Reset view</button></div>
    <div className="viewer-canvas" ref={mount} />
    {error && <div className="viewer-error">{error}</div>}
    <div className="viewer-caption"><span>{filename}</span><span>DRAG TO ORBIT · SCROLL TO ZOOM</span></div>
  </div>
}
