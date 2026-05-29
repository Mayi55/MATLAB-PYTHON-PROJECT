function configureCategoryUI(app, category)
if strcmp(category, 'Root Finding Methods')
    app.RootPanel.Visible = 'on';
    app.MatrixPanel.Visible = 'off';
    app.UIAxes.Visible = 'on';
    app.UITable.Visible = 'on';
    app.MatrixResultPanel.Visible = 'off';
else
    app.RootPanel.Visible = 'off';
    app.MatrixPanel.Visible = 'on';
    app.UIAxes.Visible = 'off';
    app.UITable.Visible = 'off';
    app.MatrixResultPanel.Visible = 'on';
end
end