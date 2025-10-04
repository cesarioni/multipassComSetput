import bpy
import os
import pathlib
import pprint
C = bpy.context


def setupRender():
    scene = bpy.context.scene
    scene.use_nodes = True
    offset = 5500
    FileBaseName = getFileBaseName()
    #loop on every view layer
    for counter, viewLayer in enumerate(bpy.context.scene.view_layers):
        thePasses = setupRenderPasses(viewLayer)
        #Create routes for passes
        PassesArray = setupCombinePasses(thePasses, 3400, (offset*counter)-50, viewLayer.name)
        #Create routes for lightgroups
        ##setupLGs(PassesArray[1], 3400, (offset*counter)-50, viewLayer.name, True)  
        #setupLGs(3400, (offset*counter)-50, viewLayer.name, False)

        
def getFileBaseName():
    fileName = bpy.path.basename(bpy.context.blend_data.filepath)
    fileName = fileName.split(".")
    baseName = fileName[0]
    baseName = baseName.split("_")
    return baseName[0]

def setupCombinePasses(thePasses, xPos, yPos, viewLayerName):
    reroutesArray=[]
    ofsset=150
    for count, thePass in enumerate(thePasses):
        currentReroute = createDot(thePass ,xPos, yPos-ofsset*count)
        reroutesArray.append(currentReroute)
    passesOperation(reroutesArray, viewLayerName)
    return reroutesArray

def createDot(mylabel,xPos,yPos):
    rerouteNode = bpy.context.scene.node_tree.nodes.new(type="NodeReroute")
    rerouteNode.label = mylabel
    rerouteNode.location=[xPos, yPos]
    return rerouteNode

def createSwitch(xPos, yPos, label):
    nodeSwitch = bpy.context.scene.node_tree.nodes.new(type="CompositorNodeSwitch")
    nodeSwitch.location=[xPos, yPos]
    nodeSwitch.label= label
    ##bpy.data.scenes["Scene"].node_tree.nodes["Switch.005"].inputs[0].default_value = (0.800047, 0, 0.681489, 1)
    return nodeSwitch

def passesOperation(PassReroute, viewLayerName):
    lightCombined = combineElements(PassReroute[4], PassReroute[5], 'ADD', 1)
    diffLight = combineElements(lightCombined, PassReroute[6], 'MULTIPLY', 2)
    glossyCombined = combineElements(PassReroute[7], PassReroute[8], 'ADD', 1)
    diffGlossy = combineElements(glossyCombined , PassReroute[9], 'MULTIPLY', 2)
    transCombined = combineElements(PassReroute[10], PassReroute[11], 'ADD', 1)
    diffTrans = combineElements(transCombined , PassReroute[12], 'MULTIPLY', 2)
    transLightCombined = combineElements(diffLight, diffTrans, 'ADD', 3)
    totalGlossyCombined = combineElements(diffGlossy, transLightCombined, 'ADD', 3.5)
    copyAlpha_passes = getAlpha(totalGlossyCombined, PassReroute[1])
    
def combineElements(element1, element2, mathOp, posOffset):
    theoffset = 100 * posOffset
    mixNode = createMixNode(mathOp, element1.location.x+theoffset , element1.location.y)
    bpy.context.scene.node_tree.links.new(element1.outputs[0], mixNode .inputs[1])
    bpy.context.scene.node_tree.links.new(element2.outputs[0], mixNode .inputs[2])
    mixNode.hide=True
    return mixNode

def getAlpha(element, alphaOutput, posOffset = 500):
    setAlphaNode = bpy.context.scene.node_tree.nodes.new(type="CompositorNodeSetAlpha")
    setAlphaNode.mode = 'REPLACE_ALPHA'
    positionNodes(setAlphaNode, element.location.x+posOffset, element.location.y)
    bpy.context.scene.node_tree.links.new(element.outputs[0], setAlphaNode.inputs[0])
    bpy.context.scene.node_tree.links.new(alphaOutput.outputs[0], setAlphaNode.inputs[1])
    setAlphaNode.hide=True
    return setAlphaNode

def createMixNode(blendType, xPos, yPos):
    mixNode = bpy.context.scene.node_tree.nodes.new(type="CompositorNodeMixRGB")
    mixNode.blend_type= blendType
    mixNode.location=[xPos, yPos]
    mixNode.hide=True
    return mixNode

def positionNodes(myNode, xPos, yPos):
    myNode.location.x = xPos
    myNode.location.y = yPos
    
def createOutputsB(element, prefix, format, filename):
    render_output = bpy.context.scene.node_tree.nodes.new(type="CompositorNodeOutputFile")
    render_output.layer_slots.clear()
    render_output.layer_slots.new(filename)
    filepath = bpy.data.filepath
    subPath = os.path.join(os.path.dirname(filepath), getFileBaseName(), prefix)
    render_output.base_path=subPath
    render_output.format.file_format='OPEN_EXR'
    render_output.format.color_depth='32'
    render_output.format.color_management = 'OVERRIDE'
    render_output.format.view_settings.view_transform='Standard'
    positionNodes(render_output, element.location.x+20, element.location.y+20)
    bpy.context.scene.node_tree.links.new(element.outputs[0], render_output.inputs[0])
    render_output.hide = True
    return render_output
    
def setupRenderPasses(theViewLayer, usePasses = True):
    passes = []
    passes.append("NoisyImage")
    passes.append("Alpha")
    theViewLayer.use_pass_z = True
    passes.append("ZDepth")
    theViewLayer.use_pass_mist = True
    passes.append("Mist")
    theViewLayer.use_pass_diffuse_direct = True
    passes.append("DiffDir")
    theViewLayer.use_pass_diffuse_indirect = True
    passes.append("DiffInd")
    theViewLayer.use_pass_diffuse_color = True
    passes.append("DiffCol")
    theViewLayer.use_pass_glossy_direct = True
    passes.append("GlossDir")
    theViewLayer.use_pass_glossy_indirect = True
    passes.append("GlossInd")
    theViewLayer.use_pass_glossy_color = True
    passes.append("GlossCol")
    theViewLayer.use_pass_transmission_direct = False
    passes.append("TransDir")
    theViewLayer.use_pass_transmission_indirect = False
    passes.append("TransInd")
    theViewLayer.use_pass_transmission_color = False
    passes.append("TransCol")
    return passes  

setupRender()