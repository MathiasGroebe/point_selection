# Point selection algorithms

A QGIS plugin that provides different point selection algorithms:

 - [Discrete isolation](https://doi.org/10.1007/s42489-021-00079-y) (Gröbe)
 - [Label grid](https://github.com/mapbox/postgis-vt-util/blob/master/src/LabelGrid.sql) (MapBox)
 
These QGIS tools can help identify local minima and maxima in a point dataset. This can be useful for cartographic generalization or analysis. While Discrete isolation do not depend on the map projection, Label grid relies on the point data's projection. You can use the PostgreSQL/PostGIS implementation of [Discrete isolation](https://github.com/MathiasGroebe/discrete_isolation) or [Label grid](https://github.com/mapbox/postgis-vt-util/blob/master/src/LabelGrid.sql), which is the better choice for huge datasets.
For further details, please see the following publication: [Scale-Dependent Point Selection Methods for Web Maps](https://doi.org/10.1007/s42489-021-00079-y).

## Examples

### Discrete isolation

Calculates the discrete isolation distance for points with numerical attributes. The isolation is the distance from one point to the closest point with a higher (Max option) or lower (Min option) attribute value. Any numerical attribute can be used, e.g., elevation (for peaks) or population (for populated places). The isolation distance can be calculated in layer units or meters based on the ellipsoid.

![Usage example Discrete isolation](example_images/discrete_isolation_gui.png)

The output can be visualized with a graduated layer.

![Example output Discrete isolation](example_images/discrete_isolation_example.png)

### Label grid

Creates a grid and checks which grid cell contains which points. Afterward, the point with the highest (Max option) or lowest (Min option) value in each cell is set to 1, and all others are set to 0 in the column for selected points. You can choose which type of grid you prefer for computing: rectangles, diamonds, or hexagons. The tool will create the grid according to your specified size. Please provide two numerical columns: one for storing the grid cell's ID and one for holding the selection. The grid ID column can be used for inspection; a value of -1 means that the point lies in no grid cell.

![Usage example Label grid](example_images/label_grid_gui.png)

The output can be visualized with a categorized layer; you can also add the grid as a reference.

![Example output from the Label grid function](example_images/label_grid_example.png)

It is also possible to use any other grid or polygon layer to select the highest or lowest value in each polygon using the "Label Grid with Predefined" algorithm.

![Example for the usage of other polygons with the Label grid function](example_images/label_grid_predefined_grid.png)

### How to get and prepare the example data

The examples use data about peaks from OpenStreetMap. You can also use other numerical attributes for points, e.g., the population of cities. To get the data, you can use the [Overpass API](https://overpass-turbo.eu/). If you want to extract the peaks, you have to search for the tag combination `natural=peak`. A query like this will do so:

```
[out:json][timeout:25];
// gather results
(
  // query part for: “natural=peak”
  node["natural"="peak"]({{bbox}});
  way["natural"="peak"]({{bbox}});
  relation["natural"="peak"]({{bbox}});
);
// print results
out body;
>;
out skel qt;
```

It is better to do this for a small region rather than a larger one, or you may run into problems. Afterward, export the result as GeoJSON and load it into QGIS. To use Label grid, you have to project the data. Web Mercator is always an option, but it is not generally the right choice. Additionally, you have to convert the `ele` attribute from text to a number using the field calculator and the expression `try(to_real("ele"), 0)`. To store the isolation, importance, selection, etc., you have to add another numeric field to the data.
