function configureMethodUI(app, method)
app.Input1Field.Visible = 'on';
app.Input2Field.Visible = 'on';
app.xlLabel.Visible = 'on';
app.xuLabel.Visible = 'on';

switch method
    case 'Incremental Search'
         app.xlLabel.Text = 'xl:';
         app.xuLabel.Text = 'dx:';          % Input2 = step size, NOT upper bound
         app.Input2Field.Visible = 'on';

         app.UITable.ColumnName = {'Iteration','xl','dx','xu','f(xl)','f(xu)','f(xl)*f(xu)','Remarks'};

    case 'Bisection'
        app.xlLabel.Text = 'xl:';
        app.xuLabel.Text = 'xu:';
        app.Input2Field.Visible = 'on';
        
        app.UITable.ColumnName = {'Iteration','xl','xr','xu','f(xl)','f(xr)','Ea','f(xl)*f(xr)','Remark'};

    case 'False Position'
        app.xlLabel.Text = 'xl:';
        app.xuLabel.Text = 'xu:';
        app.Input2Field.Visible = 'on';

         app.UITable.ColumnName = {'Iteration','xl','xu','xr','Ea','f(xl)','f(xu)','f(xr)','f(xl)*f(xr)','Remark'};

    case 'Newton-Raphson'
        app.xlLabel.Text = 'x0:';
        app.Input2Field.Visible = 'off';   % Hide entirely
        app.xuLabel.Visible = 'off';

        app.UITable.ColumnName = {'Iteration','xi','f(xi)','f''(xi)','xi+1','Ea'};

    case 'Secant'
        app.xlLabel.Text = 'x(i-1):';
        app.xuLabel.Text = 'x(i):';
        app.Input2Field.Visible = 'on';

        app.UITable.ColumnName = {'Iteration','xi-1','xi','xi+1','Ea','f(xi-1)','f(xi)','f(xi+1)'};
end
end