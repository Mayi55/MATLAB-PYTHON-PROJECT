function validateInputs(value,name)

if isempty(value)
    error([name,' is required']);
end

if isnan(value)
    error([name,' must be numeric']);
end

end

