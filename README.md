## Ribbon UI

An Ribbon UI for FreeCAD, based on the PyQtRibbon library (https://github.com/haiiliin/pyqtribbon).
This ribbon is based the work of Geolta (https://github.com/geolta/FreeCAD-Ribbon) and HakanSeven (https://github.com/HakanSeven12/Modern-UI) for the Modern-UI workbench.

![Screenshot_light](https://codeberg.org/apebbers/FreeCAD-Ribbon/raw/branch/Develop/Resources/Images/Screenshot.png)
![Closeup_Light](https://codeberg.org/apebbers/FreeCAD-Ribbon/raw/branch/Develop/Resources/Images/Screenshot_CloseUP.png)


![Screenshot_Dark](https://codeberg.org/apebbers/FreeCAD-Ribbon/raw/branch/Develop/Resources/Images/Screenshot_DarkMode.png)
![Closeup_Dark](https://codeberg.org/apebbers/FreeCAD-Ribbon/raw/branch/Develop/Resources/Images/Screenshot_DarkMode_CloseUP.png)

The FreeCAD ribbon provides the following functions and features:

* Replace the default toolbars with a ribbon based on the original toolbars
* The ribbon design is stored in a Json file for easy modification of the ribbon design.
* A Ribbon Design dialog is provided for easy customization. (The changes are stored in the Json file). With this dialog you can:
  * Set the button size to small, medium or large for:
    * For individual buttons
    * For one panel
    * For more panels
    * For all panels in a workbench
    * for all panels in every workbench
  * Include/exclude toolbars to be used as a panel in the ribbon
  * Include/exclude workbenches
  * Combine panels into your own custom panel
  * Create your own custom panel with any button across workbenches
  * Change the order of the panels
  * Change the order of the buttons
  * Set your own text for the buttons
* You can apply your own stylesheet
* And much more...

See the [wiki page](https://github.com/APEbbers/FreeCAD-Ribbon/wiki) for more details and on how to customize the Ribbon to your preference.
In the [Road map](https://github.com/APEbbers/FreeCAD-Ribbon/wiki/07-%E2%80%90-Road-map) you can see the development plan for the Ribbon.
Please note that the road map is a live document that can change over time.

## Videos of the beta functionalities:
  * [Add a new panel](https://codeberg.org/apebbers/FreeCAD-Ribbon/src/branch/Develop/Resources/Videos/Add%20a%20newPanel%20-%201.webm)
  * [Customize the quick access toolbar](https://codeberg.org/apebbers/FreeCAD-Ribbon/src/branch/Develop/Resources/Videos/Customise%20quick%20toolbar%20-%201.webm)
  * [Combine panels](https://codeberg.org/apebbers/FreeCAD-Ribbon/src/branch/Develop/Resources/Videos/Combine%20panels%20-%201.webm)
  * [Create a dropdown button](https://codeberg.org/apebbers/FreeCAD-Ribbon/src/branch/Develop/Resources/Videos/Create%20dropdown%20button%20-%201.webm)
  * [Re-order tabs](https://codeberg.org/apebbers/FreeCAD-Ribbon/src/branch/Develop/Resources/Videos/Re-order%20tabs%20-1.webm)
  * [Tab groups](https://codeberg.org/apebbers/FreeCAD-Ribbon/src/branch/Develop/Resources/Videos/TabGroups%20-%201.webm)
  * [Macro buttons](https://codeberg.org/apebbers/FreeCAD-Ribbon/src/branch/Develop/Resources/Videos/Macro%20button%20-%201.webm)

## Installation

### Install via the Addon Manager

1. Open FreeCAD [Addon Manager](https://wiki.freecad.org/Std_AddonMgr).
1. Search for 'FreeCAD-Ribbon'.
1. Click on 'Install'.

Result: Addon will be installed and FreeCAD will prompt for a restart.
Accept prompt and FreeCAD will restart with the Ribbon addon included.

Note: See [wiki page/installation](https://github.com/APEbbers/FreeCAD-Ribbon/wiki/01-%E2%80%90-Installation) for other ways to install.


## Deinstallation

1. Remove the Ribbon UI via the addon manager.
1. Restart FreeCAD.
1. When you restarted you don't see any toolbar. There are 2 options:
   1. If have the "Save and Restore" addon installed, you can use it to restore all toolbars.
      Go to "Tools" and click on "Save and restore". a Dialog will show.
      Click on "Restore toolbars".  
      ![SaveAndRestore](https://codeberg.org/apebbers/SaveAndRestore/raw/branch/Develop/Resources/Images/Dialog%20-%201.png)  
1. Use a macro to restore the toolbars:
   1. Create a new macro (Macro menu -> macros...-> create macro)
   1. Paste this code in to the new macro.
   
       ```python
       from PySide import QtCore, QtGui, QtWidgets
       mw = FreeCADGui.getMainWindow()
       mw.menuBar().show()
   
       WBList = FreeCADGui.listWorkbenches()
       for WB in WBList:
           FreeCADGui.activateWorkbench(WB)
           for tb in mw.findChildren(QtWidgets.QToolBar):
               tb.show()
       ```
   
   1. Execute the macro
   1. Restart FreeCAD.

## Discussion

Feel free to discuss this addon on the [FreeCAD Forum](https://forum.freecad.org/viewtopic.php?t=91353).

## Known Issues

* When the Assembly4 Workbench is installed, make sure that the internal assembly workbench is placed before the Assembly4 workbench. If not, the ribbon for the internal assembly will show the wrong panel named "Assembly".

## License

GPL v3.0 (see [LICENSE](LICENSE))
