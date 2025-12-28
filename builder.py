import adsk.core, adsk.fusion, traceback

class CabinetCommandExecuteHandler(adsk.core.CommandEventHandler):
    def __init__(self):
        super().__init__()
    def notify(self, args):
        try:
            app = adsk.core.Application.get()
            design = adsk.fusion.Design.cast(app.activeProduct)
            root = design.rootComponent
            inputs = args.command.commandInputs

            # Значения (из мм в см для API Fusion 360)
            h = inputs.itemById('body_h').value  # Высота по Y
            w = inputs.itemById('body_w').value  # Ширина по X
            d = inputs.itemById('body_d').value  # Глубина по Z
            th = inputs.itemById('body_th').value
            toe_h = inputs.itemById('toe_h').value
            dr_th = inputs.itemById('door_th').value
            gap = inputs.itemById('door_gap').value
            
            back_th = 0.3 # Толщина задней стенки (ХДФ)

            newOcc = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            cab = newOcc.component
            cab.name = "Cabinet_With_Back"

            # Функция: Скетч на XZ (пол), выдавливание по Y (вверх)
            def draw_p(name, x, z, y_start, width_p, depth_p, height_extrude):
                sketches = cab.sketches
                xzPlane = cab.xZConstructionPlane 
                sketch = sketches.add(xzPlane)
                
                lines = sketch.sketchCurves.sketchLines
                lines.addTwoPointRectangle(adsk.core.Point3D.create(x, z, 0), 
                                         adsk.core.Point3D.create(x + width_p, z + depth_p, 0))
                
                prof = sketch.profiles.item(0)
                extrudes = cab.features.extrudeFeatures
                extInput = extrudes.createInput(prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
                
                distance = adsk.core.ValueInput.createByReal(height_extrude)
                extInput.setDistanceExtent(False, distance)
                
                if y_start != 0:
                    offset = adsk.fusion.OffsetStartDefinition.create(adsk.core.ValueInput.createByReal(y_start))
                    extInput.startExtent = offset

                ext_f = extrudes.add(extInput)
                ext_f.bodies.item(0).name = name

            # --- СБОРКА ---

            # 1. ЦОКОЛЬ
            draw_p("Цоколь", 2.0, 2.0, 0, w - 4.0, 1.8, toe_h)

            # 2. ДНО
            draw_p("Дно", 0, 0, toe_h, w, d, th)

            # 3. БОКОВИНЫ
            s_h = h - toe_h - th*2
            draw_p("Бок Левый", 0, 0, toe_h + th, th, d, s_h)
            draw_p("Бок Правый", w - th, 0, toe_h + th, th, d, s_h)

            # 4. КРЫШКА
            draw_p("Крышка", 0, 0, h - th, w, d, th)

            # 5. ЗАДНЯЯ СТЕНКА (Спина)
            # Рисуем на полу узкую полоску толщиной 3мм в самом конце глубины (Z = d)
            # Выдавливаем вверх от дна до крышки
            draw_p("Спинка", 0, d, toe_h + th, w, back_th, s_h)

            # 6. ДВЕРЬ
            draw_p("Дверь", gap, -dr_th, toe_h + gap, w - gap*2, dr_th, h - toe_h - gap*2)

        except:
            if adsk.core.Application.get().userInterface:
                adsk.core.Application.get().userInterface.messageBox('Ошибка:\n{}'.format(traceback.format_exc()))