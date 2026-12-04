def explain_tree(model, features):
    import shap
    return shap.TreeExplainer(model)(features)
