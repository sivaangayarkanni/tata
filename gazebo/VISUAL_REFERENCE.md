# EdgeRakshak AI - Visual Reference Guide

## World Layout (Top View)

```
                    North (Y+)
                        ↑
                        │
    Vegetation          │          Vegetation
    Palm Tree ●         │         ● Palm Tree
    (-40, 5)            │         (30, 5.5)
                        │
    ════════════════════╬════════════════════  Road (100m × 3.5m)
    ──┬──┬──┬──┬──┬──┬──┼──┬──┬──┬──┬──┬──    Dashed white line
    ════════════════════╬════════════════════
    ○   ◐       ●       │   ●     ●         ● Potholes:
    Small Med   Large   │  Med  Small   Large   ○ Small (0.3m)
                        │                       ◐ Medium (0.5m)
    Palm Tree ●         │         ● Palm Tree   ● Large (0.7m)
    (-30, -5)           │         (40, -5.5)
                        │
    [House]             │         Bush
    (-45, -15)          │         (20, 4)
                        │
West (-X) ←─────────────┼─────────────────→ East (+X)
                        │
                        │ START: (0, 0)
                        │ Vehicle spawn point
                        ↓
                    South (Y-)
```

## Side View (Vehicle Perspective)

```
                 Moonlight (weak)
                      ↓
        ☾
                    Camera FOV (110°)
                        ╱│╲
                      ╱  │  ╲
                    ╱    │    ╲
    ╔═══════════╗ ╱      │      ╲ ╔═══════════╗
    ║ Headlight ║        │        ║ Headlight ║
    ║  (Left)   ║◄───────┼────────►║  (Right)  ║
    ╚═══════════╝        │        ╚═══════════╝
         30m range       │         30m range
                         │
    ┌────────────────────┴────────────────────┐
    │        Simple Car (2.0m × 1.0m)         │  ← 0.4m camera height
    │  ╔════════════════════════════════════╗ │
    │  ║         Chassis (Blue)             ║ │  ← 0.15m chassis height
    │  ╚════════════════════════════════════╝ │
    │   ⊙───────────────────────────────⊙    │  ← 0.1m wheel height
    └─────────────────────────────────────────┘
    ═══════════════════════════════════════════  ← Road surface
              ╱                    ╲
         Pothole                Pothole
    (0.05-0.12m deep)      (0.05-0.12m deep)
```

## Camera View (What the AI sees)

```
╔══════════════════════════════════════════════════════════════╗
║                    Camera Feed (640×480)                     ║
║                                                              ║
║  Sky (Very Dark - 0.05, 0.05, 0.1)                         ║
║  ─────────────────────────────────────────────────────────  ║
║                                                              ║
║    🌴        🌴                             🌴       🌴      ║  ← Palm trees
║   Palm      Palm                           Palm     Palm     ║
║                                                              ║
║  ═══════════════════════╤═══════════════════════════════    ║  ← Road edges
║  ───────────────────────┼───────────────────────────────    ║  ← Center line
║                         │   Headlight illumination          ║
║           ●             │             ◐                      ║  ← Potholes
║         Pothole         │           Pothole                  ║
║  ═══════════════════════╧═══════════════════════════════    ║
║                    Dark Vegetation                           ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
     ▲                                                    ▲
     └─────────────── 110° Field of View ───────────────┘
```

## Night Lighting Breakdown

```
Total Scene Illumination = Ambient + Moon + Headlights

1. AMBIENT (Very weak - objects barely visible)
   RGB: (0.1, 0.1, 0.15)
   Coverage: Entire scene
   Effect: Minimal base visibility

2. MOONLIGHT (Weak directional)
   RGB: (0.15, 0.15, 0.2)
   Direction: (~30° angle from above)
   Coverage: Entire scene (directional)
   Effect: Subtle top lighting, soft shadows

3. VEHICLE HEADLIGHTS (Primary illumination)
   RGB: (1.0, 1.0, 0.9) - Warm white
   Type: Spot lights (cone-shaped)
   Range: 30 meters forward
   Angle: 34° inner, 57° outer
   Effect: Strong illumination on road ahead
   Shadows: Hard shadows (cast_shadows=true)

Result: 
- Road ahead: Well lit (by headlights)
- Road sides: Dimly lit (ambient + moon)
- Far distance: Very dark (beyond 30m)
- Objects: Visible only in headlight cone
```

## Pothole Size Comparison

```
Small Pothole (2×)          Medium Pothole (2×)         Large Pothole (2×)
 ┌────────┐                  ┌──────────┐               ┌───────────┐
 │        │                  │          │               │           │
 │  0.3m  │ 0.10m deep       │   0.5m   │ 0.16m deep   │   0.7m    │ 0.24m deep
 │ radius │                  │  radius  │               │  radius   │
 └────────┘                  └──────────┘               └───────────┘

 Severity: Minor             Severity: Medium           Severity: Large/Critical
 Detection: Easy             Detection: Easy            Detection: Very Easy
 Risk: Low                   Risk: Moderate             Risk: High
```

## Vehicle Models Comparison

### Simple Car
```
     ┌─────────────────────────────┐
     │   Camera (0.8m forward)     │ ← 0.4m height
     └──────────┬──────────────────┘
    ╔═══════════╧═══════════════════╗
    ║                               ║ ← 0.3m chassis height
    ║     Chassis (2.0m × 1.0m)    ║
    ║         Blue color            ║
    ╚═══════════════════════════════╝
     ⊙──────────────────────────⊙    ← 0.15m radius wheels
   Front                       Rear
   Wheels (2×)                 Wheels (2×)
   
Total mass: 23kg (15kg chassis + 8kg wheels)
Drive: Differential (4-wheel)
Control: Tank-style steering
```

### Two-Wheeler
```
           🎥 Camera (handlebar-mounted)
           │ ← 0.9m height
    ╔══════╧════════╗
    ║  Handlebar   ║ ← 0.9m height
    ╚══════╤════════╝
          ╔╧══════════════╗
          ║     Body      ║ ← 0.5m height
          ║ (1.8m × 0.4m) ║
          ║   Red color   ║
          ╚═══════════════╝
           ⊙            ⊙   ← 0.3m radius wheels
         Front        Rear
         Wheel        Wheel

Total mass: 87kg (80kg body + 7kg wheels)
Drive: Differential (2-wheel)
Control: Motorcycle-style
```

## Road Features Detail

### Asphalt Road
```
═════════════════════════════════════════════════
      3.5m wide (narrow rural road)
═════════════════════════════════════════════════
                  100m long
                     ↓
    ╔═══════════════════════════════════════════╗
    ║                                           ║
    ║   Dark grey asphalt (0.2, 0.2, 0.2)      ║ ← Main road
    ║   with crack overlay (0.12, 0.12, 0.12)  ║
    ║                                           ║
    ╚═══════════════════════════════════════════╝
    
Friction: 0.9 (realistic asphalt grip)
Thickness: 0.02m (2cm)
Elevation: 0.01m above ground
```

### Road Markings
```
    ═══════════════════════════════════════════
    ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─  ← White center line
    ═══════════════════════════════════════════
    
    Dash pattern:
    ██████ (2m dash) + 8m gap + ██████ (2m dash) + ...
    
    Color: White (0.9, 0.9, 0.9)
    Width: 0.1m
    Height: 0.001m (1mm above road)
```

## Palm Tree Structure

```
         ╱╲╱╲╱╲╱╲
       ╱  Leaves  ╲   ← 1.2m radius sphere
      ╱   (Green)  ╲     Height: 3.5m
     ╱──────────────╲
            │
            │          ← Brown trunk
            │             Radius: 0.2m
            │             Height: 3.0m
            │
    ════════════════   ← Ground level

Total height: ~4.7m (trunk + leaves)
Color: Trunk (0.4, 0.25, 0.12), Leaves (0.15, 0.4, 0.15)
Positioned: 5-6m from road edges
```

## Village House

```
       ╱╲╱╲╱╲╱╲╱╲╱╲
      ╱   Roof    ╲  ← Brown (0.5, 0.25, 0.12)
     ╱  (7m×5m)    ╲    Height: 3.5m
    ╱──────────────╲
    ┌──────────────┐
    │              │
    │    Walls     │  ← Beige (0.7, 0.6, 0.5)
    │  (6m × 4m)   │    Height: 3.0m
    │              │
    └──────────────┘
    ════════════════  ← Ground
    
Location: (-45, -15) - off to the side
Total height: ~3.5m
Purpose: Environmental realism
```

## Coordinate System

```
              +Y (North)
                 ↑
                 │
                 │
    -X ←─────────┼─────────→ +X
    (West)       │       (East)
                 │
                 │
                 ↓
              -Y (South)

    +Z: Up (sky direction)
    -Z: Down (ground direction)

Vehicle facing: +X direction (forward)
Camera facing: +X direction (road ahead)
Spawn point: (0, 0, 0.2) with yaw=0
```

## Detection Zones

```
╔════════════════════════════════════════════════════════════╗
║                   Camera Detection Zones                    ║
╠════════════════════════════════════════════════════════════╣
║                                                            ║
║  CRITICAL ZONE (0-5m):                                    ║
║  ░░░░░░░░░░░░░░░░░░  Immediate braking required          ║
║                                                            ║
║  WARNING ZONE (5-15m):                                    ║
║  ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  Slow down, prepare to avoid        ║
║                                                            ║
║  INFO ZONE (15-30m):                                      ║
║  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓  Track object, early warning         ║
║                                                            ║
║  BEYOND 30m: Headlight range limit, low visibility       ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

## YOLO Bounding Box Examples

### Expected Detections in Camera View

```
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║                    ┌──────────────┐                          ║
║                    │  Palm Tree   │                          ║
║                    │ (background) │                          ║
║                    └──────────────┘                          ║
║                                                              ║
║  ═══════════════════════════════════════════════════════    ║
║  ───────────────────────────────────────────────────────    ║
║                                                              ║
║              ┌──────────┐      ┌────────────┐               ║
║              │ Pothole  │      │  Pothole   │               ║
║              │  Small   │      │  Medium    │               ║
║              └──────────┘      └────────────┘               ║
║                                                              ║
║  ═══════════════════════════════════════════════════════    ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

YOLO Format (normalized):
class x_center y_center width height

Example:
pothole 0.35 0.65 0.08 0.06  ← Small pothole (left)
pothole 0.58 0.68 0.12 0.09  ← Medium pothole (center-right)
```

## Performance Expectations

### Camera Feed Analysis

```
┌─────────────────────────────────────────┐
│  Camera Performance                     │
├─────────────────────────────────────────┤
│  Resolution:     640 × 480 pixels       │
│  FPS:            30 frames/sec          │
│  Latency:        ~33ms per frame        │
│  Format:         RGB8 (3 bytes/pixel)   │
│  Bandwidth:      ~27.6 MB/s             │
│  Encoding:       Uncompressed           │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  YOLO Inference (Target)                │
├─────────────────────────────────────────┤
│  Model:          YOLOv8n / YOLO11n      │
│  Input size:     640 × 480 (native)     │
│  Inference:      <40ms per frame        │
│  Total latency:  <75ms (camera + YOLO)  │
│  Effective FPS:  ~13-15 fps             │
└─────────────────────────────────────────┘
```

---

## Color Palette Reference

```
╔══════════════════════════════════════════════════════════════╗
║  Scene Colors (Night Mode)                                   ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  ▓▓ Sky/Background:     RGB(0.05, 0.05, 0.1)  Very dark    ║
║  ▓▓ Ambient:            RGB(0.1, 0.1, 0.15)   Dark blue    ║
║  ▓▓ Asphalt Road:       RGB(0.2, 0.2, 0.2)    Dark grey    ║
║  ░░ Road Cracks:        RGB(0.12, 0.12, 0.12) Darker grey  ║
║  ▒▒ Potholes:           RGB(0.1, 0.1, 0.1)    Nearly black ║
║  ██ Road Markings:      RGB(0.9, 0.9, 0.9)    White        ║
║  ░░ Ground:             RGB(0.25, 0.3, 0.2)   Dark green   ║
║  ▓▓ Palm Trunk:         RGB(0.4, 0.25, 0.12)  Brown        ║
║  ██ Palm Leaves:        RGB(0.15, 0.4, 0.15)  Dark green   ║
║  ▒▒ Bushes:             RGB(0.15, 0.35, 0.15) Dark green   ║
║  ▓▓ House Walls:        RGB(0.7, 0.6, 0.5)    Beige        ║
║  ░░ House Roof:         RGB(0.5, 0.25, 0.12)  Brown        ║
║  ██ Car Chassis:        RGB(0.3, 0.5, 0.9)    Blue         ║
║  ▓▓ Two-Wheeler Body:   RGB(0.9, 0.15, 0.15)  Red          ║
║  ░░ Wheels:             RGB(0.2, 0.2, 0.2)    Dark grey    ║
║  ██ Headlights:         RGB(1.0, 1.0, 0.9)    Warm white   ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
```

---

This visual reference provides a clear mental model of the simulation environment!
