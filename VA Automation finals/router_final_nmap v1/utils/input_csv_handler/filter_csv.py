def filter_csv(df, selected_assets):
    # Filter based on selected assets
    filtered_df = df[df["nodename"].isin(selected_assets)]
    
    # Group by nodetype and format the output
    grouped_data = []
    for nodename, group in filtered_df.groupby("nodename"):
        group_data = group.drop(columns=["nodename"]).to_dict(orient="records")
        grouped_data.append({"nodename": nodename, "data": group_data})
    
    return grouped_data

