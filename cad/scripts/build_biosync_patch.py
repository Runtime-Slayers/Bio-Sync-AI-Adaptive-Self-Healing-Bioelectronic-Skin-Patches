"""BioSync-AI v4.0 Parametric 3D CAD Assembly (Build123d / OpenCASCADE).

Upgrades the v3.0 19-solid wearable bioelectronic patch to a 23-solid v4.0
architecture directly supporting bare-metal real-time ISR safety & PBPK control:
  1. Vitrimer self-healing skin-contact substrate with OECT window, outlet port & perimeter tear-relief groove
  2. OECT 4x4 biosensor array module + gold interposer
  3. Microfluidic drug reservoir & pinch-valve cartridge (0-collision RES_X=-17.5, R=6.8 mm)
  4. Fail-closed spring-return mechanical 0-deg cam collar & hard end-stop lug (<2 us ISR latch support)
  5. Over-pressure elastomeric reservoir sealing cap
  6. Core-1 & MCP6001 AFE grounded EMI shield fence
  7. LiPo 3.7V 200mAh pouch battery
  8. 4x M2 brass standoffs
  9. 4-layer flex-rigid carrier PCB with cam pass-through slot
 10. ESP32-S3-WROOM-1 edge AI module
 11. SG90-class micro-servo valve actuator + rotary pinch cam
 12. 0.96" SSD1306 OLED telemetry display + bezel
 13. 16-pixel WS2812B NeoPixel status ring
 14. Pain override tactile button
 15. Top medical-grade protective shell with cutouts & clamping bosses
 16. 4x M2 fastener screws
"""

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    BuildSketch,
    Color,
    Compound,
    Cylinder,
    Locations,
    Mode,
    Plane,
    RectangleRounded,
    chamfer,
    extrude,
    fillet,
)

# ---------------------------------------------------------------------------
# Parametric Design Dimensions (mm)
# ---------------------------------------------------------------------------
PATCH_L = 62.0
PATCH_W = 44.0
PATCH_R = 8.0
SUB_H = 1.4

STANDOFF_H = 3.2
PCB_Z0 = SUB_H + STANDOFF_H  # 4.6 mm
PCB_H = 1.6
PCB_Z1 = PCB_Z0 + PCB_H  # 6.2 mm
PCB_L = 54.0
PCB_W = 36.0
PCB_R = 5.0

SHELL_WALL = 2.4
SHELL_Z_TOP = 14.2
SHELL_ROOF = 1.6
SHELL_CAVITY_TOP = SHELL_Z_TOP - SHELL_ROOF  # 12.6 mm

MOUNT_POS = [(-24.0, -14.0), (24.0, -14.0), (-24.0, 14.0), (24.0, 14.0)]

OECT_X, OECT_Y = 14.0, 7.5
RES_X, RES_Y = -17.5, 0.0
CAM_X, CAM_Y = -7.0, 0.0
LIPO_X, LIPO_Y = 8.0, -9.0
ESP_X, ESP_Y = 10.0, -7.0
OLED_X, OLED_Y = 9.5, 9.0
SERVO_X, SERVO_Y = -14.0, 0.0
BTN_X, BTN_Y = 22.5, -6.0
AFE_SHIELD_X, AFE_SHIELD_Y = 23.6, 2.0


def build_vitrimer_substrate():
    with BuildPart() as bp:
        with BuildSketch(Plane.XY):
            RectangleRounded(PATCH_L, PATCH_W, PATCH_R)
        extrude(amount=SUB_H)

        # Through-pocket for OECT biosensor core
        with Locations((OECT_X, OECT_Y, 0.0)):
            Box(12.2, 12.2, SUB_H + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        # Microfluidic outlet port through substrate
        with Locations((RES_X, RES_Y, -0.05)):
            Cylinder(radius=1.6, height=SUB_H + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        # v4.0 Vitrimer strain-relief groove (top skin seal perimeter) directing shear across GPIO 7 tripwire first
        with Locations((0.0, -PATCH_W / 2.0 + 3.2, SUB_H - 0.35)):
            Box(32.0, 1.0, 0.4, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        # M2 mounting bores
        with Locations([(x, y, -0.05) for x, y in MOUNT_POS]):
            Cylinder(radius=1.1, height=SUB_H + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        chamfer(bp.edges().filter_by(Plane.XY).group_by(Axis.Z)[0], length=0.3)

    part = bp.part
    part.label = "Vitrimer_SelfHealing_Substrate"
    part.color = Color(0.18, 0.68, 0.58, 0.92)
    return part


def build_oect_sensor():
    with BuildPart() as bp:
        with Locations((OECT_X, OECT_Y, 0.1)):
            Box(11.6, 11.6, SUB_H - 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((OECT_X, OECT_Y, SUB_H)):
            Box(14.0, 14.0, 0.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((OECT_X, OECT_Y, SUB_H + 0.4)):
            Box(6.0, 8.0, PCB_Z0 - (SUB_H + 0.4), align=(Align.CENTER, Align.CENTER, Align.MIN))
        well_pts = [
            (OECT_X + dx, OECT_Y + dy, 0.0)
            for dx in (-3.6, -1.2, 1.2, 3.6)
            for dy in (-3.6, -1.2, 1.2, 3.6)
        ]
        with Locations(well_pts):
            Cylinder(radius=0.55, height=0.1, align=(Align.CENTER, Align.CENTER, Align.MIN))

    part = bp.part
    part.label = "OECT_Biosensor_Array"
    part.color = Color(0.85, 0.67, 0.22)
    return part


def build_microfluidic_cartridge():
    with BuildPart() as bp:
        with Locations((RES_X, RES_Y, SUB_H)):
            Cylinder(radius=6.8, height=STANDOFF_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((RES_X, RES_Y, SUB_H + 0.6)):
            Cylinder(radius=5.0, height=STANDOFF_H - 0.6 + 0.05, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        with Locations((RES_X, RES_Y, 0.2)):
            Cylinder(radius=1.45, height=SUB_H - 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((-10.5, 0.0, SUB_H)):
            Box(8.5, 3.6, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((CAM_X, CAM_Y, SUB_H)):
            Cylinder(radius=2.3, height=2.2, align=(Align.CENTER, Align.CENTER, Align.MIN))

    part = bp.part
    part.label = "Microfluidic_Drug_Cartridge"
    part.color = Color(0.25, 0.62, 0.90, 0.85)
    return part


def build_reservoir_sealing_cap():
    """v4.0 Elastomeric pressure-relief sealing diaphragm seated inside reservoir top recess (Z=4.0..4.6)."""
    with BuildPart() as bp:
        with Locations((RES_X, RES_Y, SUB_H + STANDOFF_H - 0.6)):
            Cylinder(radius=4.95, height=0.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
            # Center compliance dome
            Cylinder(radius=1.8, height=0.45, align=(Align.CENTER, Align.CENTER, Align.MIN))
    part = bp.part
    part.label = "Reservoir_Compliance_Cap_v4"
    part.color = Color(0.32, 0.78, 0.88, 0.90)
    return part


def build_failclosed_spring_collar():
    """v4.0 Mechanical fail-closed 0-deg return spring collar & positive end-stop around cam shaft (Z=3.6..4.55)."""
    with BuildPart() as bp:
        with Locations((CAM_X, CAM_Y, SUB_H + 2.2)):
            Cylinder(radius=2.95, height=0.95, align=(Align.CENTER, Align.CENTER, Align.MIN))
            Cylinder(radius=1.55, height=1.05, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        # Positive mechanical 0-deg end-stop lug docked against cam boss (X = -3.7)
        with Locations((CAM_X + 2.8, CAM_Y, SUB_H + 2.2)):
            Box(1.4, 2.2, 0.95, align=(Align.CENTER, Align.CENTER, Align.MIN))

    part = bp.part
    part.label = "FailClosed_Spring_Collar_v4"
    part.color = Color(0.88, 0.42, 0.20)
    return part


def build_vitrimer_tripwire_bus():
    """v4.0 Dual-path copper/graphene tear-tripwire bus linking perimeter strain groove up to PCB GPIO 7 (Z=1.4..4.6)."""
    with BuildPart() as bp:
        # Conductive perimeter bar along substrate top (Z=1.4..1.75)
        with Locations((0.0, -PATCH_W / 2.0 + 4.4, SUB_H)):
            Box(28.0, 1.1, 0.35, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Vertical rigid-flex riser pillar docking cleanly to Carrier PCB bottom at Y=-16.5 (Z=1.75..4.6)
        with Locations((-12.0, -16.5, SUB_H + 0.35)):
            Box(2.2, 2.0, PCB_Z0 - (SUB_H + 0.35), align=(Align.CENTER, Align.CENTER, Align.MIN))

    part = bp.part
    part.label = "Vitrimer_GPIO7_Tripwire_Bus_v4"
    part.color = Color(0.92, 0.72, 0.24)
    return part


def build_afe_emi_shield_can():
    """v4.0 Grounded EMI shield fence isolating MCP6001 AFE & Core-1 ISR comparator trace from MT3608 boost."""
    with BuildPart() as bp:
        with Locations((AFE_SHIELD_X, AFE_SHIELD_Y, PCB_Z1)):
            Box(4.8, 6.0, 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((AFE_SHIELD_X, AFE_SHIELD_Y, PCB_Z1 - 0.05)):
            Box(3.6, 4.8, 1.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    part = bp.part
    part.label = "MCP6001_Core1_EMI_Shield_v4"
    part.color = Color(0.68, 0.72, 0.78)
    return part


def build_lipo_battery():
    with BuildPart() as bp:
        with Locations((LIPO_X, LIPO_Y, SUB_H)):
            Box(21.0, 13.0, STANDOFF_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        fillet(bp.edges().filter_by(Axis.Z), radius=1.2)

    part = bp.part
    part.label = "LiPo_Battery_3V7_200mAh"
    part.color = Color(0.75, 0.77, 0.80)
    return part


def build_standoffs():
    solids = []
    for idx, (x, y) in enumerate(MOUNT_POS):
        with BuildPart() as bp:
            with Locations((x, y, SUB_H)):
                Cylinder(radius=2.1, height=STANDOFF_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
                Cylinder(radius=1.1, height=STANDOFF_H + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        s = bp.part
        s.label = f"M2_Brass_Standoff_{idx+1}"
        s.color = Color(0.78, 0.62, 0.25)
        solids.append(s)
    return solids


def build_carrier_pcb():
    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(PCB_Z0)):
            RectangleRounded(PCB_L, PCB_W, PCB_R)
        extrude(amount=PCB_H)

        with Locations((CAM_X, CAM_Y, PCB_Z0 - 0.05)):
            Box(6.2, 6.2, PCB_H + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        with Locations([(x, y, PCB_Z0 - 0.05) for x, y in MOUNT_POS]):
            Cylinder(radius=1.1, height=PCB_H + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    part = bp.part
    part.label = "Carrier_PCB_4Layer_FlexRigid"
    part.color = Color(0.08, 0.42, 0.22)
    return part


def build_esp32_module():
    with BuildPart() as bp:
        with Locations((ESP_X, ESP_Y, PCB_Z1)):
            Box(18.0, 15.0, 0.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((ESP_X - 1.5, ESP_Y, PCB_Z1 + 0.8)):
            Box(13.0, 13.0, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))

    part = bp.part
    part.label = "ESP32_S3_EdgeAI_Module"
    part.color = Color(0.72, 0.75, 0.78)
    return part


def build_micro_servo_and_cam():
    with BuildPart() as bp:
        with Locations((SERVO_X, SERVO_Y, PCB_Z1)):
            Box(16.5, 10.2, 5.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((CAM_X, CAM_Y, SUB_H + 2.2)):
            Cylinder(radius=1.5, height=PCB_Z1 - (SUB_H + 2.2), align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations(((SERVO_X + CAM_X) / 2.0, 0.0, PCB_Z1)):
            Box(9.0, 4.4, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN))

    part = bp.part
    part.label = "SG90_MicroServo_Valve_Actuator"
    part.color = Color(0.16, 0.40, 0.78)
    return part


def build_oled_display():
    with BuildPart() as bp:
        with Locations((OLED_X, OLED_Y, PCB_Z1)):
            Box(22.0, 12.0, 2.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((OLED_X, OLED_Y, PCB_Z1 + 2.4)):
            Box(19.6, 10.0, 5.2, align=(Align.CENTER, Align.CENTER, Align.MIN))

    part = bp.part
    part.label = "SSD1306_OLED_Telemetry_Display"
    part.color = Color(0.10, 0.12, 0.16)
    return part


def build_neopixel_ring():
    with BuildPart() as bp:
        with Locations((SERVO_X, SERVO_Y, PCB_Z1 + 5.2)):
            Cylinder(radius=8.8, height=1.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
            Cylinder(radius=5.8, height=1.3, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    part = bp.part
    part.label = "WS2812B_NeoPixel_Status_Ring"
    part.color = Color(0.95, 0.95, 0.98)
    return part


def build_pain_button():
    with BuildPart() as bp:
        with Locations((BTN_X, BTN_Y, PCB_Z1)):
            Box(4.8, 4.8, 3.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((BTN_X, BTN_Y, PCB_Z1 + 3.2)):
            Cylinder(radius=1.8, height=4.4, align=(Align.CENTER, Align.CENTER, Align.MIN))

    part = bp.part
    part.label = "Pain_Override_Tactile_Button"
    part.color = Color(0.82, 0.18, 0.22)
    return part


def build_top_enclosure():
    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(SUB_H)):
            RectangleRounded(PATCH_L, PATCH_W, PATCH_R)
        extrude(amount=SHELL_Z_TOP - SUB_H)

        with BuildSketch(Plane.XY.offset(SUB_H - 0.05)):
            RectangleRounded(PATCH_L - 2 * SHELL_WALL, PATCH_W - 2 * SHELL_WALL, max(2.0, PATCH_R - SHELL_WALL))
        extrude(amount=SHELL_CAVITY_TOP - SUB_H + 0.05, mode=Mode.SUBTRACT)

        boss_pts = [(x, y, PCB_Z1) for x, y in MOUNT_POS]
        with Locations(boss_pts):
            Cylinder(radius=2.3, height=SHELL_CAVITY_TOP - PCB_Z1 + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN))

        with Locations((OLED_X, OLED_Y, SHELL_CAVITY_TOP - 0.1)):
            Box(20.0, 10.4, SHELL_ROOF + 0.3, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        with Locations((SERVO_X, SERVO_Y, SHELL_CAVITY_TOP - 0.1)):
            Cylinder(radius=9.0, height=SHELL_ROOF + 0.3, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        with Locations((BTN_X, BTN_Y, SHELL_CAVITY_TOP - 0.1)):
            Cylinder(radius=2.1, height=SHELL_ROOF + 0.3, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        with Locations([(x, y, PCB_Z1 - 0.05) for x, y in MOUNT_POS]):
            Cylinder(radius=1.15, height=SHELL_Z_TOP - PCB_Z1 + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        with Locations([(x, y, SHELL_Z_TOP - 0.9) for x, y in MOUNT_POS]):
            Cylinder(radius=2.1, height=1.1, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

        fillet(bp.edges().filter_by(Plane.XY).group_by(Axis.Z)[-1], radius=0.6)

    part = bp.part
    part.label = "Medical_Grade_Protective_Shell"
    part.color = Color(0.92, 0.94, 0.97, 0.45)
    return part


def build_fasteners():
    solids = []
    for idx, (x, y) in enumerate(MOUNT_POS):
        with BuildPart() as bp:
            with Locations((x, y, 1.0)):
                Cylinder(radius=0.95, height=SHELL_Z_TOP - 1.9, align=(Align.CENTER, Align.CENTER, Align.MIN))
            with Locations((x, y, SHELL_Z_TOP - 0.9)):
                Cylinder(radius=1.9, height=0.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
        s = bp.part
        s.label = f"M2_Fastener_Screw_{idx+1}"
        s.color = Color(0.55, 0.58, 0.62)
        solids.append(s)
    return solids


def build_assembly():
    parts = [
        build_vitrimer_substrate(),
        build_oect_sensor(),
        build_microfluidic_cartridge(),
        build_reservoir_sealing_cap(),
        build_failclosed_spring_collar(),
        build_vitrimer_tripwire_bus(),
        build_lipo_battery(),
        *build_standoffs(),
        build_carrier_pcb(),
        build_esp32_module(),
        build_afe_emi_shield_can(),
        build_micro_servo_and_cam(),
        build_oled_display(),
        build_neopixel_ring(),
        build_pain_button(),
        build_top_enclosure(),
        *build_fasteners(),
    ]
    asm = Compound(children=parts)
    asm.label = "BioSync_AI_Patch_v4_Assembly"
    return asm


result = build_assembly()
