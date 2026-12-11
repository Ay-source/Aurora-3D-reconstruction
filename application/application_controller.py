class ApplicationController:
    def __init__(self, manager, viewport, scene_panel, properties_panel):
        self.manager = manager
        self.viewport = viewport
        self.scene_panel = scene_panel
        self.properties_panel = properties_panel
        self.selected_id = None

    def add_layer(self, layer):
        self.viewport.add_cloud(layer)
        self.scene_panel.add_layer(layer)
        self.selected_id = layer.id
        self.properties_panel.set_layer(layer)
        self.scene_panel.select_layer(layer.id)

    def select_layer(self, layer_id):
        self.selected_id = layer_id
        layer = self.manager.layers.get(layer_id)
        if layer:
            self.properties_panel.set_layer(layer)

    def set_visibility(self, layer_id, visible):
        self.manager.layers[layer_id].visible = visible
        self.viewport.set_visibility(layer_id, visible)

    def remove_layer(self, layer_id):
        self.manager.remove(layer_id)
        self.viewport.remove_cloud(layer_id)
        self.scene_panel.remove_layer(layer_id)
        if self.selected_id == layer_id:
            self.selected_id = None
            self.properties_panel.set_layer(None)

    def set_color_mode(self, mode):
        if self.selected_id:
            layer = self.manager.layers.get(self.selected_id)
            if layer:
                layer.color_mode = mode
                self.viewport.update_cloud(layer)

    def clear_scene(self):
        for layer_id in list(self.manager.layers):
            self.remove_layer(layer_id)
