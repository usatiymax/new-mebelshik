import adsk.core, adsk.fusion, traceback
from . import interface

_handlers = []

def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui  = app.userInterface

        cmdDefs = ui.commandDefinitions
        # Очистка старой кнопки
        oldCmd = cmdDefs.itemById('MebelMaker')
        if oldCmd: oldCmd.deleteMe()

        # Создание новой кнопки
        cmdDef = cmdDefs.addButtonDefinition('MebelMaker', 'Мебельщик', 'Создать шкаф', '')
        
        onCreated = interface.CabinetCommandCreatedHandler(_handlers)
        cmdDef.commandCreated.add(onCreated)
        _handlers.append(onCreated)

        # Добавляем в панель SOLID -> CREATE
        createPanel = ui.allToolbarPanels.itemById('SolidCreatePanel')
        createPanel.controls.addCommand(cmdDef).isPromoted = True

    except:
        if ui: ui.messageBox('Ошибка:\n{}'.format(traceback.format_exc()))

def stop(context):
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        cmdDef = ui.commandDefinitions.itemById('MebelMaker')
        if cmdDef: cmdDef.deleteMe()
        panel = ui.allToolbarPanels.itemById('SolidCreatePanel')
        btn = panel.controls.itemById('MebelMaker')
        if btn: btn.deleteMe()
    except: pass