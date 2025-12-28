import adsk.core, adsk.fusion, traceback
from . import builder

class CabinetCommandCreatedHandler(adsk.core.CommandCreatedEventHandler):
    def __init__(self, handlers):
        super().__init__()
        self.handlers = handlers
        
    def notify(self, args):
        try:
            cmd = args.command
            inputs = cmd.commandInputs
            
            # Вкладка BODY
            tabBody = inputs.addTabCommandInput('tab_body', 'Корпус')
            tabBody.children.addValueInput('body_h', 'Высота', 'mm', adsk.core.ValueInput.createByReal(72.0))
            tabBody.children.addValueInput('body_w', 'Ширина', 'mm', adsk.core.ValueInput.createByReal(60.0))
            tabBody.children.addValueInput('body_d', 'Глубина', 'mm', adsk.core.ValueInput.createByReal(50.0))
            tabBody.children.addValueInput('body_th', 'Толщина ЛДСП', 'mm', adsk.core.ValueInput.createByReal(1.8))

            # Вкладка TOE
            tabToe = inputs.addTabCommandInput('tab_toe', 'Цоколь')
            tabToe.children.addValueInput('toe_h', 'Высота цоколя', 'mm', adsk.core.ValueInput.createByReal(10.0))

            # Вкладка DOOR
            tabDoor = inputs.addTabCommandInput('tab_door', 'Дверь')
            tabDoor.children.addValueInput('door_th', 'Толщина фасада', 'mm', adsk.core.ValueInput.createByReal(1.8))
            tabDoor.children.addValueInput('door_gap', 'Зазор', 'mm', adsk.core.ValueInput.createByReal(0.2))

            # Подключаем логику построения
            onExecute = builder.CabinetCommandExecuteHandler()
            cmd.execute.add(onExecute)
            self.handlers.append(onExecute)
        except:
            adsk.core.Application.get().userInterface.messageBox(traceback.format_exc())